from models import GameRoom

ROOMS: dict[str, GameRoom] = {}

def get_or_create_room(code: str) -> GameRoom:
    if code not in ROOMS:
        ROOMS[code] = GameRoom(room_id=code)
    return ROOMS[code]