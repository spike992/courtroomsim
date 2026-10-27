"""Push-to-talk voice relay and the judge's gavel.

Voice frames arrive as binary websocket messages (8 kHz mono, 8-bit mu-law,
encoded by the client). The server never decodes them: it prefixes the
sender's client_id (36 ASCII bytes) and forwards the frame to everyone else in
the room. Muted players and rooms with voice off are dropped here.
"""
import time

import rooms
from net import CLIENT_ROOMS, send, broadcast, broadcast_player_list

MAX_FRAME_BYTES = 2048          # one client frame is ~480 bytes (60 ms)
MAX_BYTES_PER_SECOND = 16000    # 2x the 8 kB/s a talking client sends


def _allow(player, size: int) -> bool:
    """Per-player byte budget, reset every second."""
    now = time.monotonic()
    if now - player.voice_window >= 1.0:
        player.voice_window = now
        player.voice_bytes = 0
    player.voice_bytes += size
    return player.voice_bytes <= MAX_BYTES_PER_SECOND


async def handle_voice_frame(client_id: str, data: bytes):
    if client_id not in CLIENT_ROOMS or not data or len(data) > MAX_FRAME_BYTES:
        return
    room = rooms.get_room(CLIENT_ROOMS[client_id])
    if room is None or not room.voice_chat_enabled:
        return
    player = room.players.get(client_id)
    if player is None or player.muted or not _allow(player, len(data)):
        return

    packet = client_id.encode("ascii") + data
    for p in list(room.players.values()):
        if p.id == client_id:
            continue
        # a dead listener must not drop the speaker's connection
        try:
            await p.ws.send_bytes(packet)
        except Exception:
            pass


async def handle_gavel(ws, client_id: str, payload: dict):
    """The judge mutes / unmutes another player. The judge can't be muted."""
    if client_id not in CLIENT_ROOMS:
        return
    room = rooms.get_room(CLIENT_ROOMS[client_id])
    if room is None:
        return
    judge = room.players.get(client_id)
    if judge is None or judge.role != "JUDGE":
        await send(ws, "ERROR", {"reason": "NOT_JUDGE"})
        return

    target = room.players.get(payload.get("player_id"))
    if target is None or target.role == "JUDGE":
        await send(ws, "ERROR", {"reason": "INVALID_TARGET"})
        return

    target.muted = bool(payload.get("muted", not target.muted))
    print(f"[GAVEL] {target.username} muted={target.muted}")
    await broadcast(room, "VOICE_MUTED", {
        "player_id": target.id,
        "username": target.username,
        "role": target.role,
        "muted": target.muted,
    })
    await broadcast_player_list(room)
