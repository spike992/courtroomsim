from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import uuid

from rooms import get_or_create_room
from models import Player

app = FastAPI()


async def broadcast_player_list(room):
    """
    Pošlje seznam vseh igralcev v lobby vsem clientom v sobi.
    """
    players = [
        {
            "id": p.id,
            "username": p.username
        }
        for p in room.players.values()
    ]

    for p in room.players.values():
        await p.ws.send_json({
            "type": "PLAYER_LIST_UPDATE",
            "payload": {
                "players": players
            }
        })


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()

    client_id = str(uuid.uuid4())
    room = None

    #CONNECT_OK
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

            #JOIN_ROOM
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

                room = get_or_create_room(room_code)

                room.players[client_id] = Player(
                    id=client_id,
                    username=username,
                    ws=ws
                )

                # potrditev clientu
                await ws.send_json({
                    "type": "ROOM_JOINED",
                    "payload": {
                        "room_id": room_code,
                        "client_id": client_id
                    }
                })

                # obvesti vse v lobbyju
                await broadcast_player_list(room)

    except WebSocketDisconnect:
        # DISCONNECT cleanup
        if room and client_id in room.players:
            del room.players[client_id]
            await broadcast_player_list(room)

    except Exception as e:
        print("WebSocket error:", e)
        if room and client_id in room.players:
            del room.players[client_id]
            await broadcast_player_list(room)