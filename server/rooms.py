import secrets
from typing import Optional, List, Dict

from models import GameRoom

ROOMS: dict[str, GameRoom] = {}

# a room's id is a code people read out to each other: no I, L or O, which look
# like 1 and 0. Keep the length in sync with CODE_LENGTH in GameState.gd.
CODE_LETTERS = "ABCDEFGHJKMNPQRSTUVWXYZ"
CODE_LENGTH = 5


def new_code() -> str:
    """A code no open room has."""
    while True:
        code = "".join(secrets.choice(CODE_LETTERS) for _ in range(CODE_LENGTH))
        if code not in ROOMS:
            return code


def clean_code(raw) -> str:
    """The code a player meant: capitals or not, with or without spaces."""
    return "".join(str(raw or "").split()).upper()


def create_room(name: str = "", password: str = "", is_public: bool = True) -> GameRoom:
    """Create a room with a fresh code and register it."""
    room_id = new_code()
    room = GameRoom(room_id=room_id, name=name, password=password, is_public=is_public)
    ROOMS[room_id] = room
    return room


def get_room(room_id: str) -> Optional[GameRoom]:
    return ROOMS.get(room_id)


def delete_room(room_id: str) -> None:
    ROOMS.pop(room_id, None)


def list_public_lobbies() -> List[Dict]:
    """Summaries of public rooms still in the lobby, for the browse list."""
    out: List[Dict] = []
    for r in ROOMS.values():
        if not r.is_public or r.room_status != "LOBBY":
            continue
        host_name = ""
        if r.host_id and r.host_id in r.players:
            host_name = r.players[r.host_id].username
        out.append({
            "room_id": r.room_id,
            "name": r.name,
            "host": host_name,
            "count": len(r.players),
            "has_password": bool(r.password),
        })
    return out


def get_or_create_room(code: str) -> GameRoom:
    """Legacy helper used by the in-game handlers, where the room always
    already exists (the client is a confirmed member). Kept for compatibility."""
    if code not in ROOMS:
        ROOMS[code] = GameRoom(room_id=code)
    return ROOMS[code]
