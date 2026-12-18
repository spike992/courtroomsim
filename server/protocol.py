from enum import Enum

class MsgType(str, Enum):
    CONNECT = "CONNECT"
    CONNECT_OK = "CONNECT_OK"
    JOIN_ROOM = "JOIN_ROOM"
    ROOM_JOINED = "ROOM_JOINED"
    PLAYER_LIST_UPDATE = "PLAYER_LIST_UPDATE"
    
    SET_VOICE_CHAT = "SET_VOICE_CHAT"
    
    ROLE_ASSIGN = "ROLE_ASSIGN"
    PHASE_CHANGE = "PHASE_CHANGE"

    SUBMIT_OPENING = "SUBMIT_OPENING"
    OPENING_POSTED = "OPENING_POSTED"

    # evidence cards (server/evidence.py). Hands arrive in CASE_ASSIGNED.evidence.
    PRESENT_EVIDENCE = "PRESENT_EVIDENCE"          # client: {evidence_id}
    EXPLAIN_EVIDENCE = "EXPLAIN_EVIDENCE"          # client, presenter only: {text}
    END_PRESENTATION = "END_PRESENTATION"          # client, presenter or judge: {}
    EVIDENCE_TURN = "EVIDENCE_TURN"                # server: {turn, round, rounds}
    EVIDENCE_PRESENTED = "EVIDENCE_PRESENTED"      # server: {role, username, turn, evidence, seconds}
    EVIDENCE_EXPLAINED = "EVIDENCE_EXPLAINED"      # server: {role, username, evidence_id, text}
    EVIDENCE_CLOSED = "EVIDENCE_CLOSED"            # server: {evidence_id, reason: DONE / TURN_OVER / PRESENTER_LEFT / TIME_UP}

    POST_CHAT = "POST_CHAT"
    CHAT_EVENT = "CHAT_EVENT"

    JUDGE_ASK = "JUDGE_ASK"
    JUDGE_QUESTION = "JUDGE_QUESTION"

    SUBMIT_FINAL = "SUBMIT_FINAL"
    FINAL_POSTED = "FINAL_POSTED"

    SUBMIT_VERDICT = "SUBMIT_VERDICT"

    GAME_RESULT = "GAME_RESULT"
    GAME_OVER = "GAME_OVER"

    ERROR = "ERROR"