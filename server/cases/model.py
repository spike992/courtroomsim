"""The CasePack data model. Every case file in this folder builds one."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Literal, Optional

Truth = Literal["GUILTY", "NOT_GUILTY"]
RoleName = Literal["JUDGE", "PROSECUTOR", "DEFENDANT"]
 
@dataclass(frozen=True)
class CasePack:
    case_id: str
    title: str
    truth: Truth
    truth_explanation: str

    public_summary: Dict
    prosecutor_private: Dict
    defendant_private: Dict

    evidence_cards: List[Dict]
    questions_pool: List[str]
    # Old format: role -> 3 witnesses with random "pro"/"anti" answers. Only kept
    # until each case gets a full witness_pool; see legacy_pool().
    witnesses: Dict[str, List[Dict]] = field(default_factory=dict)
    # New format: ~20 witnesses shared by both sides. Each question has one
    # fixed "answer" and "helps": PROSECUTOR / DEFENDANT / NEUTRAL (server-only).
    witness_pool: List[Dict] = field(default_factory=list)
    # Optional top-down map of the scene, shown to all three players. Format and
    # rules: see validate_map() in cases/__init__.py. Empty = no Map button.
    map: Dict = field(default_factory=dict)
