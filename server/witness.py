"""The WITNESS phase: a draft from one shared pool of witnesses.

The sides alternate (prosecution first), each calling CALLS_PER_SIDE witnesses
in total. A witness can only be called once. The caller asks QUESTIONS_PER_WITNESS
of the witness's 3 questions; every answer is fixed in the case file. The judge
ends each turn with ADVANCE_PHASE, and the last one moves on to DEBATE.

WITNESS_TURN marks the start of each turn (it is not a PHASE_CHANGE).
"""
import rooms
from net import CLIENT_ROOMS, send, broadcast
from cases import get_case, get_witness

CALLS_PER_SIDE = 3
QUESTIONS_PER_WITNESS = 2
TURN_ORDER = ["PROSECUTOR", "DEFENDANT"] * CALLS_PER_SIDE


def reset(room):
    room.witness_turn = None
    room.witness_turn_index = 0
    room.called_witnesses = {}
    room.active_witness = None


async def start_phase(room):
    reset(room)
    await _announce_turn(room)


async def advance(room):
    """Judge pressed Next: end the current turn. Returns True once the phase is over."""
    await _dismiss(room)
    room.witness_turn_index += 1
    if room.witness_turn_index >= len(TURN_ORDER):
        room.witness_turn = None
        return True
    await _announce_turn(room)
    return False


async def _announce_turn(room):
    room.witness_turn = TURN_ORDER[room.witness_turn_index]
    print(f"[WITNESS] Room {room.room_id} -> {room.witness_turn} (call {room.witness_turn_index + 1}/{len(TURN_ORDER)})")
    await broadcast(room, "WITNESS_TURN", {
        "turn": room.witness_turn,
        "round": room.witness_turn_index // 2 + 1,
        "rounds": CALLS_PER_SIDE,
    })


async def _dismiss(room):
    """Walk the witness on the stand off for everyone."""
    active = room.active_witness
    if active is None:
        return
    room.active_witness = None
    await broadcast(room, "WITNESS_DISMISSED", {"role": active["role"], "witness_id": active["witness_id"]})


def _player_room(client_id):
    if client_id not in CLIENT_ROOMS:
        return None, None
    room = rooms.get_room(CLIENT_ROOMS[client_id])
    if room is None:
        return None, None
    return room, room.players.get(client_id)


async def _check_turn(ws, room, player) -> bool:
    if room.phase != "WITNESS":
        await send(ws, "ERROR", {"reason": "WRONG_PHASE"})
        return False
    if player.role != room.witness_turn:
        await send(ws, "ERROR", {"reason": "NOT_YOUR_TURN"})
        return False
    return True


async def handle_call(ws, client_id: str, payload: dict):
    room, player = _player_room(client_id)
    if player is None or not await _check_turn(ws, room, player):
        return

    # one witness per turn
    if room.active_witness is not None or _called_this_turn(room):
        await send(ws, "ERROR", {"reason": "WITNESS_ALREADY_CALLED"})
        return

    witness_id = payload.get("witness_id")
    witness = get_witness(get_case(room.case_id), witness_id)
    if witness is None:
        await send(ws, "ERROR", {"reason": "UNKNOWN_WITNESS"})
        return
    if witness_id in room.called_witnesses:
        await send(ws, "ERROR", {"reason": "WITNESS_TAKEN"})
        return

    room.called_witnesses[witness_id] = {"role": player.role, "turn": room.witness_turn_index}
    room.active_witness = {"role": player.role, "witness_id": witness_id, "asked": []}
    print(f"[WITNESS] {player.username} ({player.role}) called {witness['name']}")

    await broadcast(room, "WITNESS_CALLED", {
        "role": player.role,
        "witness_id": witness_id,
        "name": witness["name"],
        "description": witness.get("description", ""),
        "questions": [{"id": q["id"], "text": q["text"]} for q in witness["questions"]],
        "max_questions": QUESTIONS_PER_WITNESS,
    })


async def handle_ask(ws, client_id: str, payload: dict):
    room, player = _player_room(client_id)
    if player is None or not await _check_turn(ws, room, player):
        return

    active = room.active_witness
    if active is None:
        await send(ws, "ERROR", {"reason": "NO_WITNESS_CALLED"})
        return
    if len(active["asked"]) >= QUESTIONS_PER_WITNESS:
        await send(ws, "ERROR", {"reason": "NO_QUESTIONS_LEFT"})
        return

    question_id = payload.get("question_id")
    if question_id in active["asked"]:
        await send(ws, "ERROR", {"reason": "QUESTION_ALREADY_ASKED"})
        return
    witness = get_witness(get_case(room.case_id), active["witness_id"])
    question = next((q for q in witness["questions"] if q["id"] == question_id), None)
    if question is None:
        await send(ws, "ERROR", {"reason": "UNKNOWN_QUESTION"})
        return

    active["asked"].append(question_id)
    remaining = QUESTIONS_PER_WITNESS - len(active["asked"])
    print(f"[WITNESS] {player.role} asked {question_id} (helps {question['helps']})")

    # "helps" stays on the server; players have to judge the answer themselves
    await broadcast(room, "WITNESS_RESPONSE", {
        "role": player.role,
        "witness_id": active["witness_id"],
        "witness_name": witness["name"],
        "question_id": question_id,
        "question_text": question["text"],
        "response_text": question["answer"],
        "remaining": remaining,
    })

    if remaining == 0:
        await _dismiss(room)


def _called_this_turn(room) -> bool:
    return any(c["turn"] == room.witness_turn_index for c in room.called_witnesses.values())
