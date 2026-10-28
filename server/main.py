from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import json
import uuid
import time

import rooms
import lobby_handlers
import voice
import witness
from net import (
    CLIENT_ROOMS,
    broadcast,
    broadcast_player_list,
    remove_player_from_room,
)
from rooms import get_or_create_room
from models import Player
from cases import get_random_case, get_case, case_view_for_role


app = FastAPI()

# minimum reading time before the judge can leave the BRIEFING phase
BRIEFING_MIN_SECONDS = 20


# --------------------------------------------------
# Shared websocket state + helpers live in net.py.
# Room lifecycle (create/join/list) lives in lobby_handlers.py.
# --------------------------------------------------


# --------------------------------------------------
# WEBSOCKET
# --------------------------------------------------

@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()

    client_id = str(uuid.uuid4())

    # CONNECT_OK
    await ws.send_json({
        "type": "CONNECT_OK",
        "payload": {
            "client_id": client_id
        }
    })

    try:
        while True:
            # text frames are JSON messages, binary frames are voice
            message = await ws.receive()
            if message["type"] == "websocket.disconnect":
                raise WebSocketDisconnect(message.get("code", 1000))
            if message.get("bytes") is not None:
                await voice.handle_voice_frame(client_id, message["bytes"])
                continue
            try:
                msg = json.loads(message.get("text") or "")
            except ValueError:
                continue
            if not isinstance(msg, dict):
                continue
            mtype = msg.get("type")
            payload = msg.get("payload", {})

            # -----------------------------
            # ROOM LIFECYCLE (create / join / list)
            # -----------------------------
            if mtype == "CREATE_ROOM":
                await lobby_handlers.handle_create_room(ws, client_id, payload)

            if mtype == "JOIN_ROOM":
                await lobby_handlers.handle_join_room(ws, client_id, payload)

            if mtype == "LIST_ROOMS":
                await lobby_handlers.handle_list_rooms(ws)

            if mtype == "SET_READY":
                await lobby_handlers.handle_set_ready(ws, client_id, payload)

            if mtype == "SET_APPEARANCE":
                await lobby_handlers.handle_set_appearance(ws, client_id, payload)

            if mtype == "LEAVE_ROOM":
                await lobby_handlers.handle_leave_room(ws, client_id)

            if mtype == "REMATCH":
                await lobby_handlers.handle_rematch(ws, client_id, payload)

            if mtype == "GAVEL_MUTE":
                await voice.handle_gavel(ws, client_id, payload)


            #-----------------------------
            # SELECT ROLE
            #-----------------------------
            if mtype == "SELECT_ROLE":

                if client_id not in CLIENT_ROOMS:
                    continue

                room_code = CLIENT_ROOMS[client_id]
                room = get_or_create_room(room_code)

                selected_role = payload.get("role")
                print(f"{room.players[client_id].username} selected {selected_role}")

                # changing seats always clears your ready flag
                room.players[client_id].ready = False

                if not selected_role:
                    room.players[client_id].role = None
                    await broadcast_player_list(room)
                    continue

                # preveri ali je role že zasedena
                for p in room.players.values():
                    if p.role == selected_role and p.id != client_id:
                        await ws.send_json({
                            "type": "ERROR",
                            "payload": {"reason": "ROLE_TAKEN"}
                        })
                        break
                else:
                    room.players[client_id].role = selected_role
                    await broadcast_player_list(room)

            #-----------------------------
            # SET VOICE CHAT    
            #-----------------------------
            if mtype == "SET_VOICE_CHAT":
                if client_id not in CLIENT_ROOMS:
                    continue

                room_code = CLIENT_ROOMS[client_id]
                room = get_or_create_room(room_code)

                if room.host_id != client_id:
                    await ws.send_json({"type": "ERROR", "payload": {"reason": "NOT_HOST"}})
                    continue

                enabled = bool(payload.get("enabled", False))
                room.voice_chat_enabled = enabled

                await broadcast_player_list(room)

            if mtype == "SET_CASE":
                await lobby_handlers.handle_set_case(ws, client_id, payload)

            #-----------------------------
            # START GAME
            #-----------------------------
            if mtype == "START_GAME":
                if client_id not in CLIENT_ROOMS:
                    continue
                
                room_code = CLIENT_ROOMS[client_id]
                room = get_or_create_room(room_code)

                # samo host lahko starta
                if room.host_id != client_id:
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {"reason": "NOT_HOST"}
                    })
                    continue

                # must be a fresh lobby (rematch resets a finished room)
                if room.room_status != "LOBBY":
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {"reason": "ALREADY_STARTED"}
                    })
                    continue

                # preveri role ready
                roles = {p.role for p in room.players.values() if p.role}
                if roles != {"JUDGE", "PROSECUTOR", "DEFENDANT"}:
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {"reason": "ROLES_NOT_READY"}
                    })
                    continue

                # everyone must be ready
                if not all(p.ready for p in room.players.values()):
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {"reason": "NOT_ALL_READY"}
                    })
                    continue

                # the host's pick from the lobby, or a random case that isn't the last one
                case = get_case(room.selected_case_id) if room.selected_case_id else get_random_case(exclude=room.last_case_id)
                room.case_id = case.case_id
                room.last_case_id = case.case_id
                room.room_status = "IN_GAME"

                # everyone reads their case file first; the judge starts the trial
                room.phase = "BRIEFING"
                room.briefing_started = time.monotonic()
                room.openings = {}
                witness.reset(room)

                # pošlji vsakemu njegovo ROLE_ASSIGN (to sproži role reveal)
                for p in room.players.values():
                    await p.ws.send_json({
                        "type": "ROLE_ASSIGN",
                        "payload": {"role": p.role}
                    })

                for p in room.players.values():
                    await p.ws.send_json({
                        "type": "CASE_ASSIGNED",
                        "payload": case_view_for_role(case, p.role)
                    })

                # server kontrolira fazo, ne client timer
                for p in room.players.values():
                    await p.ws.send_json({
                        "type": "PHASE_CHANGE",
                        "payload": {"phase": "BRIEFING"}
                    })

            #-----------------------------
            # SUBMIT OPENING
            #-----------------------------
            if mtype == "SUBMIT_OPENING":
                if client_id not in CLIENT_ROOMS:
                    continue

                room_code = CLIENT_ROOMS[client_id]
                room = get_or_create_room(room_code)

                if room.phase != "OPENING":
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {"reason": "WRONG_PHASE"}
                    })
                    continue

                player = room.players[client_id]
                role = player.role
                text = payload.get("text", "").strip()

                if not text:
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {"reason": "EMPTY_OPENING"}
                    })
                    continue

                if role in room.openings:
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {"reason": "ALREADY_SUBMITTED"}
                    })
                    continue

                room.openings[role] = text
                print(f"[OPENING] {player.username} ({role}) submitted opening")

                for p in room.players.values():
                    await p.ws.send_json({
                        "type": "OPENING_POSTED",
                        "payload": {
                            "role": role,
                            "username": player.username,
                            "text": text
                        }
                    })

                # notify when both sides have submitted — judge advances manually
                all_roles = {"PROSECUTOR", "DEFENDANT"}
                if all_roles.issubset(room.openings.keys()):
                    print(f"[OPENING] All openings in for room {room.room_id}")
                    for p in room.players.values():
                        await p.ws.send_json({
                            "type": "ALL_OPENINGS_SUBMITTED",
                            "payload": {}
                        })

            #-----------------------------
            # SUBMIT EVIDENCE
            #-----------------------------
            if mtype == "SUBMIT_EVIDENCE":
                if client_id not in CLIENT_ROOMS:
                    continue

                room_code = CLIENT_ROOMS[client_id]
                room = get_or_create_room(room_code)

                if room.phase != "EVIDENCE":
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {"reason": "WRONG_PHASE"}
                    })
                    continue

                player = room.players[client_id]
                role = player.role

                if role == "JUDGE":
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {"reason": "JUDGE_CANNOT_SUBMIT_EVIDENCE"}
                    })
                    continue

                text = payload.get("text", "").strip()
                if not text:
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {"reason": "EMPTY_EVIDENCE"}
                    })
                    continue

                entry = {
                    "role": role,
                    "username": player.username,
                    "text": text
                }
                room.evidence.append(entry)
                print(f"[EVIDENCE] {player.username} ({role}) submitted evidence")

                for p in room.players.values():
                    await p.ws.send_json({
                        "type": "EVIDENCE_REVEALED",
                        "payload": entry
                    })

            #-----------------------------
            # SUBMIT_DEBATE
            #-----------------------------
            if mtype == "SUBMIT_DEBATE":
                if client_id not in CLIENT_ROOMS:
                    continue

                room_code = CLIENT_ROOMS[client_id]
                room = get_or_create_room(room_code)

                if room.phase != "DEBATE":
                    await ws.send_json({"type": "ERROR", "payload": {"reason": "WRONG_PHASE"}})
                    continue

                player = room.players[client_id]
                role = player.role

                text = payload.get("text", "").strip()
                if not text:
                    await ws.send_json({"type": "ERROR", "payload": {"reason": "EMPTY_DEBATE"}})
                    continue

                entry = {"role": role, "username": player.username, "text": text}
                room.debate = getattr(room, "debate", [])
                room.debate.append(entry)
                print(f"[DEBATE] {player.username} ({role}) posted debate message")

                for p in room.players.values():
                    await p.ws.send_json({"type": "DEBATE_POSTED", "payload": entry})

            #-----------------------------
            # POST_CHAT (generic chat)
            #-----------------------------
            if mtype == "POST_CHAT":
                if client_id not in CLIENT_ROOMS:
                    continue

                room_code = CLIENT_ROOMS[client_id]
                room = get_or_create_room(room_code)

                player = room.players[client_id]
                text = payload.get("text", "").strip()
                if not text:
                    continue

                entry = {"role": player.role, "username": player.username, "text": text}
                room.chat = getattr(room, "chat", [])
                room.chat.append(entry)

                for p in room.players.values():
                    await p.ws.send_json({"type": "CHAT_EVENT", "payload": entry})

            #-----------------------------
            # SUBMIT_VERDICT
            #-----------------------------
            if mtype == "SUBMIT_VERDICT":
                if client_id not in CLIENT_ROOMS:
                    continue

                room_code = CLIENT_ROOMS[client_id]
                room = get_or_create_room(room_code)

                if room.phase != "VERDICT":
                    await ws.send_json({"type": "ERROR", "payload": {"reason": "WRONG_PHASE"}})
                    continue

                player = room.players[client_id]
                if player.role != "JUDGE":
                    await ws.send_json({"type": "ERROR", "payload": {"reason": "ONLY_JUDGE_CAN_VERDICT"}})
                    continue

                verdict = payload.get("verdict")
                explanation = payload.get("explanation", "").strip()
                if verdict not in {"GUILTY", "NOT_GUILTY"}:
                    await ws.send_json({"type": "ERROR", "payload": {"reason": "INVALID_VERDICT"}})
                    continue

                room.result = {"verdict": verdict, "explanation": explanation}
                room.room_status = "FINISHED"
                print(f"[VERDICT] Room {room.room_id} -> {verdict}")

                case = get_case(room.case_id)
                judge_correct = (verdict == case.truth)

                payload = room.result.copy()
                payload["openings"] = getattr(room, "openings", {})
                payload["evidence"] = getattr(room, "evidence", [])
                payload["truth"] = case.truth
                payload["judge_correct"] = judge_correct
                payload["truth_explanation"] = case.truth_explanation

                for p in room.players.values():
                    await p.ws.send_json({"type": "GAME_RESULT", "payload": payload})


            #-----------------------------
            # ADVANCE PHASE (judge only)
            #-----------------------------
            if mtype == "ADVANCE_PHASE":
                if client_id not in CLIENT_ROOMS:
                    continue

                room_code = CLIENT_ROOMS[client_id]
                room = get_or_create_room(room_code)

                player = room.players.get(client_id)
                if not player or player.role != "JUDGE":
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {"reason": "NOT_JUDGE"}
                    })
                    continue

                # WITNESS is a multi-turn phase (the draft); each Next ends a turn
                if room.phase == "WITNESS":
                    if await witness.advance(room):
                        room.phase = "DEBATE"
                        print(f"[PHASE] Room {room.room_id} -> DEBATE")
                        await broadcast(room, "PHASE_CHANGE", {"phase": "DEBATE"})
                    continue

                # give everyone time to read the case file before the trial
                if room.phase == "BRIEFING":
                    elapsed = time.monotonic() - room.briefing_started
                    if elapsed < BRIEFING_MIN_SECONDS:
                        await ws.send_json({
                            "type": "ERROR",
                            "payload": {"reason": "TOO_EARLY"}
                        })
                        continue

                next_phase = {
                    "BRIEFING": "OPENING",
                    "OPENING": "EVIDENCE",
                    "EVIDENCE": "WITNESS",
                    "DEBATE": "VERDICT",
                }.get(room.phase)

                if not next_phase:
                    continue

                room.phase = next_phase
                print(f"[PHASE] Room {room.room_id} -> {next_phase}")

                await broadcast(room, "PHASE_CHANGE", {"phase": next_phase})

                # entering the witness phase: prosecutor calls first
                if next_phase == "WITNESS":
                    await witness.start_phase(room)

            if mtype == "CALL_WITNESS":
                await witness.handle_call(ws, client_id, payload)

            if mtype == "ASK_WITNESS":
                await witness.handle_ask(ws, client_id, payload)


    # -----------------------------
    # DISCONNECT
    # -----------------------------
    except WebSocketDisconnect:
        print(f"[DISCONNECT] client {client_id}")
        await remove_player_from_room(client_id)

    except Exception as e:
        print(f"[ERROR] {e}")
        await remove_player_from_room(client_id)