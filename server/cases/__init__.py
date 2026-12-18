"""Case packs. Each case lives in its own file in this folder (case_*.py) and
defines one CASE = CasePack(...). They're picked up automatically, in file-name
order, so adding a case means adding a file.
"""
from __future__ import annotations
import importlib
import pkgutil
import random
from typing import Dict, List, Optional

from cases.model import CasePack, RoleName, Truth


def _load_cases() -> List[CasePack]:
    found = []
    for mod in sorted(m.name for m in pkgutil.iter_modules(__path__) if m.name.startswith("case_")):
        found.append(importlib.import_module(f"{__name__}.{mod}").CASE)
    for c in found:
        validate_map(c)
        validate_evidence(c)
    ids = [c.case_id for c in found]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        raise ValueError(f"duplicate case_id in cases/: {sorted(dupes)}")
    return found


MAP_ELEMENT_TYPES = {"building", "room", "door", "window", "furniture", "road", "parking", "area", "marker"}
MAP_LINE_STYLES = {"wall", "fence", "thin", "dashed"}
TRAVEL_MODES = {"walk", "drive"}


def validate_map(case_pack: CasePack) -> None:
    """Fail at server start, not mid-game, if a case's map is malformed.

    map = {
        "size": [w, h],                      # the map's own units; the client scales it to fit
        "lines": [                           # decoration, not hoverable
            {"points": [[x, y], ...], "style": "wall", "closed": False},
            {"text": "FOUNDRY ROAD", "at": [x, y]},
        ],
        "elements": [                        # hoverable, drawn in list order
            {"id": "warehouse_b", "name": "Warehouse B", "type": "building",
             "rect": [x, y, w, h],           # or "shape": [[x, y], ...] (3+ points), or "at": [x, y] for a marker
             "note": "optional second line in the tooltip"},
        ],
        "travel": [                          # optional, works both ways
            {"from": "main_gate", "to": "anvil_bar", "mode": "walk", "time": "11 min"},
        ],
    }
    """
    m = case_pack.map
    if not m:
        return
    where = f"{case_pack.case_id} map"

    def need(cond, msg):
        if not cond:
            raise ValueError(f"{where}: {msg}")

    need(isinstance(m.get("size"), list) and len(m["size"]) == 2, "size must be [w, h]")
    ids = set()
    for e in m.get("elements", []):
        eid = e.get("id")
        need(eid and eid not in ids, f"element id missing or duplicated: {eid!r}")
        ids.add(eid)
        need(e.get("name"), f"{eid}: needs a name")
        need(e.get("type") in MAP_ELEMENT_TYPES, f"{eid}: type must be one of {sorted(MAP_ELEMENT_TYPES)}")
        geo = [k for k in ("rect", "shape", "at") if k in e]
        need(len(geo) == 1, f"{eid}: give exactly one of rect / shape / at")
        if "rect" in e:
            need(len(e["rect"]) == 4, f"{eid}: rect is [x, y, w, h]")
        if "shape" in e:
            need(len(e["shape"]) >= 3, f"{eid}: shape needs 3+ points")
        if "at" in e:
            need(len(e["at"]) == 2, f"{eid}: at is [x, y]")
    for ln in m.get("lines", []):
        if "text" in ln:
            need(len(ln.get("at", [])) == 2, f"label {ln['text']!r}: at is [x, y]")
        else:
            need(len(ln.get("points", [])) >= 2, "a line needs 2+ points")
            need(ln.get("style", "wall") in MAP_LINE_STYLES, f"line style must be one of {sorted(MAP_LINE_STYLES)}")
    for t in m.get("travel", []):
        need(t.get("from") in ids and t.get("to") in ids, f"travel {t.get('from')} -> {t.get('to')}: unknown element id")
        need(t.get("mode") in TRAVEL_MODES, f"travel mode must be one of {sorted(TRAVEL_MODES)}")
        need(t.get("time"), f"travel {t['from']} -> {t['to']}: needs a time")


EVIDENCE_ROLES = {"PROSECUTOR", "DEFENDANT"}


def validate_evidence(case_pack: CasePack) -> None:
    """Fail at server start if an evidence card is malformed.

    evidence_cards = [
        {"id": "E1_GATE_CCTV", "name": "Gate Camera Stills",
         "description": "1-3 sentences, shown on the back of the card.",
         "image": "res://assets/evidence/nordsteel/gate_cctv.png",   # 96x72 pixel art; missing = placeholder
         "map_location": "main_gate",        # a map element id, or "" for no place
         "roles": ["PROSECUTOR"]},           # who holds it; both = a shared card
    ]
    """
    where = f"{case_pack.case_id} evidence"
    map_ids = {e.get("id") for e in case_pack.map.get("elements", [])} if case_pack.map else set()
    ids = set()
    for card in case_pack.evidence_cards:
        cid = card.get("id")
        if not cid or cid in ids:
            raise ValueError(f"{where}: card id missing or duplicated: {cid!r}")
        ids.add(cid)
        for key in ("name", "description", "image"):
            if not card.get(key):
                raise ValueError(f"{where}: {cid} needs a {key}")
        roles = card.get("roles") or []
        if not roles or not set(roles) <= EVIDENCE_ROLES:
            raise ValueError(f"{where}: {cid} roles must be PROSECUTOR and/or DEFENDANT")
        loc = card.get("map_location", "")
        # cases without a map keep their locations for later; with one, they must exist
        if loc and map_ids and loc not in map_ids:
            raise ValueError(f"{where}: {cid} map_location {loc!r} is not on the map")


CASES: List[CasePack] = _load_cases()


def get_case(case_id: str) -> CasePack:
    for c in CASES:
        if c.case_id == case_id:
            return c
    raise KeyError(f"Unknown case_id: {case_id}")


def get_random_case(exclude: Optional[str] = None) -> CasePack:
    pool = [c for c in CASES if c.case_id != exclude]
    if not pool:                       # only one case exists
        pool = CASES
    return random.choice(pool)


def legacy_pool(case_pack: CasePack) -> List[Dict]:
    """Stopgap for cases not yet rewritten: the 6 old witnesses become one pool.

    Each answer is fixed to the one that helps the side the witness used to
    belong to, so they behave like the new format (minus the hints).
    """
    pool = []
    for side, roster in case_pack.witnesses.items():
        for w in roster:
            pool.append({
                "id": w["id"],
                "name": w["name"],
                "description": w.get("description", ""),
                "questions": [
                    {"id": q["id"], "text": q["text"], "answer": q["pro"], "helps": side}
                    for q in w["questions"]
                ],
            })
    return pool


def witness_pool(case_pack: CasePack) -> List[Dict]:
    return case_pack.witness_pool or legacy_pool(case_pack)


def public_roster(case_pack: CasePack) -> List[Dict]:
    """What every client sees before a witness is called: names and descriptions only."""
    return [
        {"id": w["id"], "name": w["name"], "description": w.get("description", "")}
        for w in witness_pool(case_pack)
    ]


# Coaching ("push on this", "ask about that") is kept in the case files for
# authors but never sent: players get the facts and work out the tactics.
COACHING_KEYS = {"key_attacks", "evidence_strategy", "weaknesses_to_watch", "strategy_hints", "how_to_use"}


def facts_only(brief: Dict) -> Dict:
    """A private brief with the coaching removed, one level of nesting deep."""
    out = {}
    for key, val in brief.items():
        if key in COACHING_KEYS:
            continue
        if isinstance(val, dict):
            val = {k: v for k, v in val.items() if k not in COACHING_KEYS}
        out[key] = val
    return out


def case_view_for_role(case_pack: CasePack, role: RoleName) -> Dict:
    view = {
        "case_id": case_pack.case_id,
        "title": case_pack.title,
        "public_summary": case_pack.public_summary,
        "witness_pool": public_roster(case_pack),
    }
    if case_pack.map:
        view["map"] = case_pack.map
    # each side's hand; the judge holds none and sees only what is presented in court
    view["evidence"] = evidence_hand(case_pack, role)
    if role == "JUDGE":
        pass   # the judge gets only the public file (no suggested questions)
    elif role == "PROSECUTOR":
        view["private"] = facts_only(case_pack.prosecutor_private)
    elif role == "DEFENDANT":
        view["private"] = facts_only(case_pack.defendant_private)
    else:
        raise ValueError("Invalid role")
    return view


def get_witness(case_pack: CasePack, witness_id: str) -> Optional[Dict]:
    """Full witness dict (with fixed answers) from the case's pool, or None."""
    for w in witness_pool(case_pack):
        if w["id"] == witness_id:
            return w
    return None


def public_card(card: Dict) -> Dict:
    """An evidence card as clients see it. "shared" = both sides hold it."""
    return {
        "id": card["id"],
        "name": card["name"],
        "description": card["description"],
        "image": card["image"],
        "map_location": card.get("map_location", ""),
        "shared": set(card["roles"]) == EVIDENCE_ROLES,
    }


def evidence_hand(case_pack: CasePack, role: RoleName) -> List[Dict]:
    return [public_card(c) for c in case_pack.evidence_cards if role in c["roles"]]


def get_evidence(case_pack: CasePack, evidence_id: str) -> Optional[Dict]:
    """Full card dict (with its roles), or None."""
    for c in case_pack.evidence_cards:
        if c["id"] == evidence_id:
            return c
    return None


def case_list() -> List[Dict]:
    """Every case's id and title, for the lobby's case picker."""
    return [{"case_id": c.case_id, "title": c.title} for c in CASES]
