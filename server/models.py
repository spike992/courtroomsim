from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum

class Role(str, Enum):
    JUDGE = "JUDGE"
    PROSECUTOR = "PROSECUTOR"
    DEFENDANT = "DEFENDANT"

class Phase(str, Enum):
    INIT = "INIT"
    BRIEFING = "BRIEFING"
    OPENING = "OPENING"
    EVIDENCE = "EVIDENCE"
    WITNESS = "WITNESS"
    DEBATE = "DEBATE"
    JUDGE_QUESTIONS = "JUDGE_QUESTIONS"
    FINAL = "FINAL"
    VERDICT = "VERDICT"

@dataclass
class Player:
    id: str
    username: str
    role: Optional[Role] = None
    ready: bool = False
    appearance: Dict = field(default_factory=lambda: {"preset": 0})   # cosmetic only
    muted: bool = False                 # silenced by the judge's gavel
    voice_window: float = 0.0           # voice rate limit: start of the current 1 s window
    voice_bytes: int = 0                # voice bytes received in that window
    ws: any = None

@dataclass
class GameRoom:
    room_id: str                        # the code players join with (rooms.new_code)
    name: str = ""
    password: str = ""
    is_public: bool = True
    room_status: str = "LOBBY"          # LOBBY / IN_GAME / FINISHED
    phase: Phase = Phase.INIT
    players: Dict[str, Player] = field(default_factory=dict)
    truth: Optional[str] = None
    host_id: str | None = None
    case_id: str | None = None
    last_case_id: str | None = None     # avoid repeating the case on a rematch
    briefing_started: float = 0.0       # monotonic time the BRIEFING phase began
    voice_chat_enabled: bool = False
    openings: Dict[str, str] = field(default_factory=dict)   # role -> text

    # evidence system (see evidence.py)
    evidence_turn: Optional[str] = None                       # "PROSECUTOR" / "DEFENDANT" / None
    evidence_turn_index: int = 0                              # position in evidence.TURN_ORDER
    presented_evidence: List[Dict] = field(default_factory=list)   # the court record, in order
    active_evidence: Optional[Dict] = None                    # {client_id, role, evidence_id} while on show

    # witness system
    witness_turn: Optional[str] = None                        # "PROSECUTOR" / "DEFENDANT" / None
    witness_turn_index: int = 0                               # position in witness.TURN_ORDER
    called_witnesses: Dict[str, Dict] = field(default_factory=dict)   # witness_id -> {role, turn}
    active_witness: Optional[Dict] = None                     # {role, witness_id, asked: [question_id]}
    selected_case_id: str = ""                                # host's pick in the lobby; "" = random