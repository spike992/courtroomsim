"""Shared websocket state and helpers, used by both main.py and lobby_handlers.py.

Kept in its own module so the lobby/room handlers can live outside main.py
without a circular import.
"""
import rooms

# client_id -> room_id
CLIENT_ROOMS: dict[str, str] = {}


async def send(ws, msg_type: str, payload: dict | None = None):
    await ws.send_json({"type": msg_type, "payload": payload or {}})


async def broadcast(room, msg_type: str, payload: dict | None = None):
    for p in room.players.values():
        await p.ws.send_json({"type": msg_type, "payload": payload or {}})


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
            "witness_bias": room.witness_bias,
        },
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

    await broadcast_player_list(room)


async def dismiss_active_witness(room, role: str):
    """If `role` has a witness on the stand, walk them off for everyone."""
    if role in room.witnesses_called:
        await broadcast(room, "WITNESS_DISMISSED", {"role": role})


def username_exists(room, username: str) -> bool:
    return any(p.username.lower() == username.lower() for p in room.players.values())
