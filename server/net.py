"""Shared websocket state and helpers, used by both main.py and lobby_handlers.py.

Kept in its own module so the lobby/room handlers can live outside main.py
without a circular import.
"""
import rooms
from cases import case_list

# client_id -> room_id
CLIENT_ROOMS: dict[str, str] = {}


async def send(ws, msg_type: str, payload: dict | None = None):
    await ws.send_json({"type": msg_type, "payload": payload or {}})


async def send_player(player, msg_type: str, payload: dict | None = None):
    """Send to another player. Their dead socket must never hurt the caller."""
    try:
        await player.ws.send_json({"type": msg_type, "payload": payload or {}})
    except Exception as e:
        print(f"[SEND] {msg_type} to {player.username} failed: {e!r}")


async def broadcast(room, msg_type: str, payload: dict | None = None):
    # list(): someone may leave while we are awaiting a send
    for p in list(room.players.values()):
        await send_player(p, msg_type, payload)


async def broadcast_player_list(room):
    players = [
        {"id": p.id, "username": p.username, "role": p.role, "ready": p.ready,
         "appearance": p.appearance, "muted": p.muted}
        for p in room.players.values()
    ]
    await broadcast(room, "PLAYER_LIST_UPDATE", {
        "players": players,
        "host_id": room.host_id,
        "room_code": room.room_id,
        "room_name": room.name,
        "room_status": room.room_status,
        "settings": {
            "voice_chat_enabled": room.voice_chat_enabled,
            "case_id": room.selected_case_id,
        },
        "cases": case_list(),
    })


async def remove_player_from_room(client_id: str):
    """Remove a player, hand off host if needed, delete the room if it empties."""
    if client_id not in CLIENT_ROOMS:
        return

    room_id = CLIENT_ROOMS.pop(client_id)
    room = rooms.get_room(room_id)
    if room is None:
        return

    if client_id in room.players:
        username = room.players[client_id].username
        del room.players[client_id]
        print(f"[REMOVE] {username} removed from room {room_id}")

    if room.host_id == client_id:
        room.host_id = next(iter(room.players.keys()), None)

    if not room.players:
        rooms.delete_room(room_id)
        print(f"[ROOM] {room_id} deleted (empty)")
        return

    # an evidence card on show leaves with its presenter
    # (imported here: evidence.py imports this module)
    import evidence
    await evidence.on_player_left(room, client_id)

    await broadcast_player_list(room)


def username_exists(room, username: str) -> bool:
    return any(p.username.lower() == username.lower() for p in room.players.values())
