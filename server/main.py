from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import uuid

from rooms import get_or_create_room
from models import Player
from cases import get_random_case, case_view_for_role


app = FastAPI()

CLIENT_ROOMS: dict[str, str] = {}


# --------------------------------------------------
# HELPERS
# --------------------------------------------------

async def broadcast_player_list(room):
    players = [
        {
            "id": p.id,
            "username": p.username,
            "role": p.role
        }
        for p in room.players.values()
    ]

    for p in room.players.values():
        await p.ws.send_json({
            "type": "PLAYER_LIST_UPDATE",
            "payload": {
                "players": players,
                "host_id": room.host_id,
                "settings": {
                    "voice_chat_enabled": room.voice_chat_enabled
                }
            }
        })


async def remove_player_from_room(client_id: str):
    """
    Odstrani igralca iz sobe in broadcasta update.
    """
    if client_id not in CLIENT_ROOMS:
        return

    room_code = CLIENT_ROOMS[client_id]
    room = get_or_create_room(room_code)

    if client_id in room.players:
        username = room.players[client_id].username
        del room.players[client_id]
        print(f"[REMOVE] {username} removed from room {room_code}")
        await broadcast_player_list(room)
    # če je host odšel, izberi novega
    if room.host_id == client_id:
        room.host_id = next(iter(room.players.keys()), None)
    del CLIENT_ROOMS[client_id]


def username_exists(room, username: str) -> bool:
    for p in room.players.values():
        if p.username.lower() == username.lower():
            return True
    return False

 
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
            msg = await ws.receive_json()
            mtype = msg.get("type")
            payload = msg.get("payload", {})

            # -----------------------------
            # JOIN ROOM
            # -----------------------------
            if mtype == "JOIN_ROOM":

                room_code = payload.get("room_code")
                username = payload.get("username")

                if not room_code or not username:
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {
                            "reason": "MISSING_ROOM_OR_USERNAME"
                        }
                    })
                    continue

                # Če je že v sobi → odstrani
                if client_id in CLIENT_ROOMS:
                    old_room = CLIENT_ROOMS[client_id]
                    if old_room != room_code:
                        await remove_player_from_room(client_id)

                room = get_or_create_room(room_code)

                # Preveri duplicate username
                if username_exists(room, username):
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {
                            "reason": "USERNAME_ALREADY_EXISTS"
                        }
                    })
                    continue

                #Dodaj igralca
                room.players[client_id] = Player(
                    id=client_id,
                    username=username,
                    ws=ws
                )

                CLIENT_ROOMS[client_id] = room_code

                print(f"[JOIN] {username} joined room {room_code}")
                if room.host_id is None:
                    room.host_id = client_id

                await ws.send_json({
                    "type": "ROOM_JOINED",
                    "payload": {
                        "room_id": room_code,
                        "client_id": client_id
                    }
                })

                await broadcast_player_list(room)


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

                # preveri ali je role že zasedena
                for p in room.players.values():
                    if p.role == selected_role:
                        await ws.send_json({
                            "type": "ERROR",
                            "payload": {"reason": "ROLE_TAKEN"}
                        })
                        break
                else:
                    # dodeli role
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

            #-----------------------------
            # START GAME
            #-----------------------------
            if mtype == "START_GAME":
                if client_id not in CLIENT_ROOMS:
                    continue
                
                room_code = CLIENT_ROOMS[client_id]
                room = get_or_create_room(room_code)

                case = get_random_case()
                room.case_id = case.case_id

                # samo host lahko starta
                if room.host_id != client_id:
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {"reason": "NOT_HOST"}
                    })
                    continue

                # preveri role ready
                roles = {p.role for p in room.players.values() if p.role}
                if roles != {"JUDGE", "PLAINTIFF", "DEFENDANT"}:
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {"reason": "ROLES_NOT_READY"}
                    })
                    continue

                room.phase = "OPENING"
                room.openings = {}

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
                        "payload": {"phase": "OPENING"}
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

                # auto-advance when all 3 roles have submitted
                all_roles = {"JUDGE", "PLAINTIFF", "DEFENDANT"}
                if all_roles.issubset(room.openings.keys()):
                    room.phase = "EVIDENCE"
                    room.evidence = []
                    print(f"[PHASE] Room {room.room_id} -> EVIDENCE")
                    for p in room.players.values():
                        await p.ws.send_json({
                            "type": "PHASE_CHANGE",
                            "payload": {"phase": "EVIDENCE"}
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

                if role == "JUDGE":
                    await ws.send_json({"type": "ERROR", "payload": {"reason": "JUDGE_CANNOT_POST_DEBATE"}})
                    continue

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
                print(f"[VERDICT] Room {room.room_id} -> {verdict}")

                # include openings and evidence for a richer result payload
                payload = room.result.copy()
                payload["openings"] = getattr(room, "openings", {})
                payload["evidence"] = getattr(room, "evidence", [])

                for p in room.players.values():
                    await p.ws.send_json({"type": "GAME_RESULT", "payload": payload})


            #-----------------------------
            # ADVANCE PHASE (host only)
            #-----------------------------
            if mtype == "ADVANCE_PHASE":
                if client_id not in CLIENT_ROOMS:
                    continue

                room_code = CLIENT_ROOMS[client_id]
                room = get_or_create_room(room_code)

                if room.host_id != client_id:
                    await ws.send_json({
                        "type": "ERROR",
                        "payload": {"reason": "NOT_HOST"}
                    })
                    continue

                next_phase = {
                    "EVIDENCE": "DEBATE",
                    "DEBATE": "JUDGE_QUESTIONS",
                    "JUDGE_QUESTIONS": "FINAL",
                    "FINAL": "VERDICT",
                }.get(room.phase)

                if not next_phase:
                    continue

                room.phase = next_phase
                print(f"[PHASE] Room {room.room_id} -> {next_phase}")

                for p in room.players.values():
                    await p.ws.send_json({
                        "type": "PHASE_CHANGE",
                        "payload": {"phase": next_phase}
                    })


    # -----------------------------
    # DISCONNECT
    # -----------------------------
    except WebSocketDisconnect:
        print(f"[DISCONNECT] client {client_id}")
        await remove_player_from_room(client_id)

    except Exception as e:
        print(f"[ERROR] {e}")
        await remove_player_from_room(client_id)