"""The EVIDENCE phase: each side presents cards from its own hand, in turns.

Every case has a few evidence cards (cases/*.py, evidence_cards). Each side holds
the cards whose "roles" name it; the judge holds none and only sees what is
presented. The sides alternate (prosecution first), PRESENTS_PER_SIDE turns
each, and present at most one card per turn. A card can only enter the record
once: a shared card presented by one side is gone for the other.

While a card is on show, its presenter can type explanations (EXPLAIN_EVIDENCE)
and closes it with END_PRESENTATION; after PRESENT_SECONDS the server closes it
anyway. The judge ends each turn with ADVANCE_PHASE (that also closes a card
still on show), and the last turn moves on to WITNESS. A turn is skipped when
that side has left or has nothing left to present.

EVIDENCE_TURN marks the start of each turn (it is not a PHASE_CHANGE).
"""
import asyncio

import rooms
from net import CLIENT_ROOMS, send, broadcast
from cases import get_case, get_evidence, public_card

PRESENTS_PER_SIDE = 2
TURN_ORDER = ["PROSECUTOR", "DEFENDANT"] * PRESENTS_PER_SIDE
MAX_EXPLANATION = 500
PRESENT_SECONDS = 90   # a card on show closes by itself after this long

_timers = set()   # keeps the running time-limit tasks referenced


def reset(room):
    room.evidence_turn = None
    room.evidence_turn_index = 0
    room.presented_evidence = []
    room.active_evidence = None


async def start_phase(room):
    """Returns True if there is nothing to present at all (go straight on)."""
    reset(room)
    return not await _announce_turn(room)


async def advance(room):
    """Judge pressed Next: end the current turn. Returns True once the phase is over."""
    await _close(room, "TURN_OVER")
    room.evidence_turn_index += 1
    return not await _announce_turn(room)


async def _announce_turn(room) -> bool:
    """Start the next turn someone can actually play. False if none is left."""
    while room.evidence_turn_index < len(TURN_ORDER):
        role = TURN_ORDER[room.evidence_turn_index]
        if _can_present(room, role):
            room.evidence_turn = role
            print(f"[EVIDENCE] Room {room.room_id} -> {role} (turn {room.evidence_turn_index + 1}/{len(TURN_ORDER)})")
            await broadcast(room, "EVIDENCE_TURN", {
                "turn": role,
                "round": room.evidence_turn_index // 2 + 1,
                "rounds": PRESENTS_PER_SIDE,
            })
            return True
        print(f"[EVIDENCE] Room {room.room_id}: {role} has nothing to present, skipping")
        room.evidence_turn_index += 1
    room.evidence_turn = None
    return False


def _can_present(room, role) -> bool:
    if not any(p.role == role for p in room.players.values()):
        return False   # that side left the game
    presented = {e["evidence"]["id"] for e in room.presented_evidence}
    case = get_case(room.case_id)
    return any(role in c["roles"] and c["id"] not in presented for c in case.evidence_cards)


async def _close(room, reason: str):
    """Take the card on show down for everyone. It stays in the record."""
    active = room.active_evidence
    if active is None:
        return
    room.active_evidence = None
    await broadcast(room, "EVIDENCE_CLOSED", {"evidence_id": active["evidence_id"], "reason": reason})


def _player_room(client_id):
    if client_id not in CLIENT_ROOMS:
        return None, None
    room = rooms.get_room(CLIENT_ROOMS[client_id])
    if room is None:
        return None, None
    return room, room.players.get(client_id)


async def handle_present(ws, client_id: str, payload: dict):
    room, player = _player_room(client_id)
    if player is None:
        return
    if room.phase != "EVIDENCE":
        await send(ws, "ERROR", {"reason": "WRONG_PHASE"})
        return
    if player.role != room.evidence_turn:
        await send(ws, "ERROR", {"reason": "NOT_YOUR_TURN"})
        return
    # one card per turn
    if room.active_evidence is not None or any(e["turn"] == room.evidence_turn_index for e in room.presented_evidence):
        await send(ws, "ERROR", {"reason": "EVIDENCE_ALREADY_PRESENTED_THIS_TURN"})
        return

    evidence_id = payload.get("evidence_id")
    card = get_evidence(get_case(room.case_id), evidence_id)
    if card is None:
        await send(ws, "ERROR", {"reason": "UNKNOWN_EVIDENCE"})
        return
    if player.role not in card["roles"]:
        await send(ws, "ERROR", {"reason": "NOT_YOUR_EVIDENCE"})
        return
    if any(e["evidence"]["id"] == evidence_id for e in room.presented_evidence):
        await send(ws, "ERROR", {"reason": "EVIDENCE_TAKEN"})
        return

    entry = {
        "role": player.role,
        "username": player.username,
        "turn": room.evidence_turn_index,
        "evidence": public_card(card),
        "explanations": [],
    }
    room.presented_evidence.append(entry)
    active = {"client_id": client_id, "role": player.role, "evidence_id": evidence_id}
    room.active_evidence = active
    print(f"[EVIDENCE] {player.username} ({player.role}) presented {evidence_id}")

    out = {k: v for k, v in entry.items() if k != "explanations"}
    out["seconds"] = PRESENT_SECONDS
    await broadcast(room, "EVIDENCE_PRESENTED", out)

    task = asyncio.create_task(_time_limit(room, active))
    _timers.add(task)
    task.add_done_callback(_timers.discard)


async def _time_limit(room, active):
    await asyncio.sleep(PRESENT_SECONDS)
    # only if that same presentation is still on show (identity, not id: a
    # rematch can present the same card again)
    if room.active_evidence is active:
        try:
            await _close(room, "TIME_UP")
        except Exception as e:   # a socket closing mid-broadcast must not kill the task noisily
            print(f"[EVIDENCE] time limit close failed: {e!r}")


async def handle_explain(ws, client_id: str, payload: dict):
    room, player = _player_room(client_id)
    if player is None:
        return
    active = room.active_evidence
    if room.phase != "EVIDENCE" or active is None or active["client_id"] != client_id:
        await send(ws, "ERROR", {"reason": "NOT_PRESENTING"})
        return
    text = str(payload.get("text", "")).strip()[:MAX_EXPLANATION]
    if not text:
        await send(ws, "ERROR", {"reason": "EMPTY_EXPLANATION"})
        return

    room.presented_evidence[-1]["explanations"].append(text)
    await broadcast(room, "EVIDENCE_EXPLAINED", {
        "role": player.role,
        "username": player.username,
        "evidence_id": active["evidence_id"],
        "text": text,
    })


async def handle_end(ws, client_id: str, payload: dict):
    """The presenter is done (the judge may also close it)."""
    room, player = _player_room(client_id)
    if player is None:
        return
    active = room.active_evidence
    if room.phase != "EVIDENCE" or active is None:
        await send(ws, "ERROR", {"reason": "NOT_PRESENTING"})
        return
    if active["client_id"] != client_id and player.role != "JUDGE":
        await send(ws, "ERROR", {"reason": "NOT_PRESENTING"})
        return
    await _close(room, "DONE")


async def on_player_left(room, client_id: str):
    """A presenter who leaves mid-presentation takes their card down with them."""
    active = room.active_evidence
    if active is not None and active["client_id"] == client_id:
        await _close(room, "PRESENTER_LEFT")
