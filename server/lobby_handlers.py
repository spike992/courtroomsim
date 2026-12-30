"""Room lifecycle handlers: create / join / list. Kept out of main.py."""
import asyncio
import time

import rooms
from models import Player
from cases import case_list
import witness
import evidence
from net import (
    CLIENT_ROOMS,
    send,
    broadcast,
    broadcast_player_list,
    remove_player_from_room,
    username_exists,
)

MAX_PLAYERS = 3
MAX_PRESETS = 4   # keep in sync with PRESETS in courtroomsim/scripts/Characters.gd
MAX_NAME_LENGTH = 20   # keep in sync with max_length on the client's name boxes (Boot.tscn, MainMenu.gd)

# wrong room codes and passwords, counted per connection
FREE_GUESSES = 3          # answered at once: typos happen
MAX_GUESS_DELAY = 4.0     # seconds; stay well below ANSWER_WAIT in MenuFeel.gd, or the client gives up
FORGET_GUESSES = 60.0     # seconds without a wrong guess, and we start counting again


def clean_username(raw):
    """Trimmed player name, or None if it's empty or too long. Clients cap it too, but can't be trusted."""
    name = str(raw or "").strip()
    if not name or len(name) > MAX_NAME_LENGTH:
        return None
    return name


def sanitize_appearance(raw) -> dict:
    """Cosmetic appearance from the client; anything invalid falls back to preset 0."""
    preset = 0
    if isinstance(raw, dict):
        try:
            preset = int(raw.get("preset", 0))
        except (TypeError, ValueError):
            preset = 0
    if not 0 <= preset < MAX_PRESETS:
        preset = 0
    return {"preset": preset}


async def refuse_guess(ws, reason: str):
    """Answer a wrong code or password: at once at first, then after 1, 2, 4, 4... seconds.
    A connection's messages are handled one by one, so its next guess waits as well."""
    now = time.monotonic()
    count, last = getattr(ws.state, "wrong_guesses", (0, now))     # ws.state lives as long as the connection
    count = count + 1 if now - last < FORGET_GUESSES else 1
    if count > FREE_GUESSES:
        await asyncio.sleep(min(2.0 ** (count - FREE_GUESSES - 1), MAX_GUESS_DELAY))
    ws.state.wrong_guesses = (count, time.monotonic())
    await send(ws, "ERROR", {"reason": reason})


_ROLE_ROTATION = {"JUDGE": "PROSECUTOR", "PROSECUTOR": "DEFENDANT", "DEFENDANT": "JUDGE"}


async def handle_create_room(ws, client_id: str, payload: dict):
    username = clean_username(payload.get("username"))
    if username is None:
        reason = "NAME_TOO_LONG" if str(payload.get("username") or "").strip() else "MISSING_USERNAME"
        await send(ws, "ERROR", {"reason": reason})
        return

    name = (payload.get("name") or "").strip() or "Untitled Room"
    password = payload.get("password") or ""
    is_public = bool(payload.get("is_public", True))

    # leave any previous room first
    if client_id in CLIENT_ROOMS:
        await remove_player_from_room(client_id)

    room = rooms.create_room(name, password, is_public)
    room.host_id = client_id
    room.players[client_id] = Player(
        id=client_id, username=username, ws=ws,
        appearance=sanitize_appearance(payload.get("appearance")),
    )
    CLIENT_ROOMS[client_id] = room.room_id
    print(f"[CREATE] {username} created '{name}' ({room.room_id}) public={is_public} pw={bool(password)}")

    await send(ws, "ROOM_CREATED", {"room_id": room.room_id, "name": room.name})
    await send(ws, "ROOM_JOINED", {"room_id": room.room_id, "client_id": client_id})
    await broadcast_player_list(room)


async def handle_join_room(ws, client_id: str, payload: dict):
    room_id = rooms.clean_code(payload.get("room_id") or payload.get("room_code"))
    username = clean_username(payload.get("username"))
    password = payload.get("password") or ""

    if username is None and str(payload.get("username") or "").strip():
        await send(ws, "ERROR", {"reason": "NAME_TOO_LONG"})
        return
    if not room_id or not username:
        await send(ws, "ERROR", {"reason": "MISSING_ROOM_OR_USERNAME"})
        return

    room = rooms.get_room(room_id)
    if room is None:
        await refuse_guess(ws, "ROOM_NOT_FOUND")
        return
    if room.room_status != "LOBBY":
        await send(ws, "ERROR", {"reason": "ROOM_IN_GAME"})
        return
    if len(room.players) >= MAX_PLAYERS:
        await send(ws, "ERROR", {"reason": "ROOM_FULL"})
        return
    if room.password and password != room.password:
        await refuse_guess(ws, "WRONG_PASSWORD")
        return
    if username_exists(room, username):
        await send(ws, "ERROR", {"reason": "USERNAME_ALREADY_EXISTS"})
        return

    # switching rooms? drop the old one first
    if client_id in CLIENT_ROOMS and CLIENT_ROOMS[client_id] != room_id:
        await remove_player_from_room(client_id)

    room.players[client_id] = Player(
        id=client_id, username=username, ws=ws,
        appearance=sanitize_appearance(payload.get("appearance")),
    )
    CLIENT_ROOMS[client_id] = room_id
    if room.host_id is None:
        room.host_id = client_id
    print(f"[JOIN] {username} joined '{room.name}' ({room_id})")

    await send(ws, "ROOM_JOINED", {"room_id": room_id, "client_id": client_id})
    await broadcast_player_list(room)


async def handle_list_rooms(ws):
    await send(ws, "ROOM_LIST", {"rooms": rooms.list_public_lobbies()})


async def handle_set_ready(ws, client_id: str, payload: dict):
    if client_id not in CLIENT_ROOMS:
        return
    room = rooms.get_room(CLIENT_ROOMS[client_id])
    if room is None:
        return
    player = room.players.get(client_id)
    if player is None:
        return
    player.ready = bool(payload.get("ready", False))
    await broadcast_player_list(room)


async def handle_set_appearance(ws, client_id: str, payload: dict):
    if client_id not in CLIENT_ROOMS:
        return
    room = rooms.get_room(CLIENT_ROOMS[client_id])
    if room is None or client_id not in room.players:
        return
    # cosmetic changes only between games, so the courtroom never changes mid-trial
    if room.room_status != "LOBBY":
        await send(ws, "ERROR", {"reason": "NOT_IN_LOBBY"})
        return
    room.players[client_id].appearance = sanitize_appearance(payload.get("appearance"))
    await broadcast_player_list(room)


async def handle_set_case(ws, client_id: str, payload: dict):
    """Host picks the case for the next game. An empty case_id means random."""
    if client_id not in CLIENT_ROOMS:
        return
    room = rooms.get_room(CLIENT_ROOMS[client_id])
    if room is None:
        return
    if room.host_id != client_id:
        await send(ws, "ERROR", {"reason": "NOT_HOST"})
        return
    if room.room_status != "LOBBY":
        await send(ws, "ERROR", {"reason": "NOT_IN_LOBBY"})
        return
    case_id = str(payload.get("case_id") or "")
    if case_id and case_id not in {c["case_id"] for c in case_list()}:
        await send(ws, "ERROR", {"reason": "UNKNOWN_CASE"})
        return
    room.selected_case_id = case_id
    await broadcast_player_list(room)


async def handle_leave_room(ws, client_id: str):
    # a deliberate leave is handled exactly like a disconnect: drop the player,
    # hand off host if needed, delete the room if it empties, update the rest.
    await remove_player_from_room(client_id)


async def handle_rematch(ws, client_id: str, payload: dict):
    if client_id not in CLIENT_ROOMS:
        return
    room = rooms.get_room(CLIENT_ROOMS[client_id])
    if room is None:
        return
    if room.host_id != client_id:
        await send(ws, "ERROR", {"reason": "NOT_HOST"})
        return

    # reset per-game state, keep players and their seats
    room.last_case_id = room.case_id        # so the next start avoids it
    room.case_id = None
    room.phase = "INIT"
    room.room_status = "LOBBY"
    room.openings = {}
    witness.reset(room)
    evidence.reset(room)   # hands are redealt from the (rotated) roles at the next start
    room.result = None
    room.debate = []
    room.chat = []

    for p in room.players.values():
        p.ready = False
        p.muted = False

    if payload.get("rotate_roles"):
        for p in room.players.values():
            if p.role in _ROLE_ROTATION:
                p.role = _ROLE_ROTATION[p.role]

    print(f"[REMATCH] room {room.room_id} reset to lobby (rotate={bool(payload.get('rotate_roles'))})")
    await broadcast(room, "REMATCH", {})
    await broadcast_player_list(room)
