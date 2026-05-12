# cases.py
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Literal, Optional
import random

Truth = Literal["GUILTY", "NOT_GUILTY"]
RoleName = Literal["JUDGE", "PLAINTIFF", "DEFENDANT"]

@dataclass(frozen=True)
class CasePack:
    case_id: str
    title: str
    truth: Truth                      # ostane samo na serverju
    truth_explanation: str            # ostane samo na serverju

    public_summary: Dict              # sodnik
    plaintiff_private: Dict           # tožilec
    defendant_private: Dict           # obtoženec

    evidence_cards: List[Dict]        # za fazo EVIDENCE (razkrivaš po kosih)
    questions_pool: List[str]         # za sodnikova vprašanja (MVP)


CASES: List[CasePack] = [
    CasePack(
        case_id="MURDER_001_NORDSTEEL",
        title="Umor na parkirišču NordSteel",
        truth="GUILTY",
        truth_explanation=(
            "Po prepiru zaradi dolga je obtoženec žrtev napadel v bližini skladišča. "
            "Nato je poskušal ustvariti šibek alibi z zgodbo o baru in preusmeriti sum na vodjo izmene."
        ),

        # -------------------------
        # JUDGE VIEW (PUBLIC)
        # -------------------------
        public_summary={
            "charge": "Umor po sporu glede denarja",
            "location": "Parkirišče tovarne NordSteel, Maribor",
            "time_window": "21:10-21:40",
            "victim": {"name": "Marko K.", "age": 34, "job": "skladiščnik"},
            "basic_facts": [
                "Žrtev je bila najdena mrtva ob 21:47.",
                "Orožje ni bilo najdeno.",
                "Na kraju so sledi boja (odrgnine na asfaltu, razmetani predmeti).",
                "V bližini je skladišče z oljem/rjo in industrijskim prahom."
            ],
        },

        # -------------------------
        # PLAINTIFF VIEW (PRIVATE)
        # -------------------------
        plaintiff_private={
            "narrative": (
                "Obtoženec je imel motiv (dolg) in močan konflikt z žrtvijo. "
                "Časovnica in posredni dokazi ga postavljajo blizu kraja dogodka."
            ),
            "strategy_hints": [
                "Pritisni na časovnico: kje je bil med 21:18 in 21:41?",
                "Sprašuj o sporočilu 'Danes to rešiva' in naj pojasni kontekst.",
                "Vleci linijo med sledmi na oblačilih in okoljem pri skladišču."
            ],
        },

        # -------------------------
        # DEFENDANT VIEW (PRIVATE)
        # -------------------------
        defendant_private={
            "narrative": (
                "Jaz nisem ubil nikogar. Bil sem v bližini, ker sem šel po pijačo in nato v bar. "
                "Žrtev je imela konflikt še z vodjo izmene, ki ima razlog, da jo utiša."
            ),
            "alibi": {
                "claim": "Bil sem v baru 'Kovač' med 21:20 in 21:35.",
                "support": "Natakarica se približno spomni naročila okoli 21:28 (ni 100% prepričana).",
                "risk": "Alibi ni popolnoma trden, ker ni računa ali kamer v baru."
            },
            "strategy_hints": [
                "Vztrajaj: CCTV ima mrtvi kot, ne dokazuje direktno kraja umora.",
                "Odpiraj alternativnega osumljenca (vodja izmene) z motivom.",
                "Sporočilo razloži kot pogovor o dolgu, ne grožnjo."
            ],
        },

        # -------------------------
        # EVIDENCE CARDS (reveal one by one)
        # -------------------------
        evidence_cards=[
            {
                "id": "E1_CCTV_GATE",
                "title": "CCTV pri rampi",
                "public_text": "Kamera pokaže obtoženca pri rampi okoli 21:18 in ponovno šele okoli 21:41.",
                "lean_plaintiff": True,
                "notes": "Ne pokaže direktno umora, ampak močno pritisne na časovnico."
            },
            {
                "id": "E2_TEXT_MESSAGE",
                "title": "Sporočilo žrtvi",
                "public_text": "Obtoženec je ob 20:55 žrtvi poslal: 'Danes to rešiva.'",
                "lean_plaintiff": True,
                "notes": "Lahko je grožnja ali pa dogovor o dolgu."
            },
            {
                "id": "E3_SECURITY_WITNESS",
                "title": "Izjava varnostnika",
                "public_text": "Varnostnik pravi, da je okoli 21:25 slišal prepir in glas, podoben obtoženčevemu.",
                "lean_plaintiff": True,
                "notes": "Priča je nezanesljiva: tema, razdalja, 'podoben glas' ni dokaz."
            },
            {
                "id": "E4_JACKET_TRACES",
                "title": "Sledi na jakni",
                "public_text": "Na jakni obtoženca so mikrosledi rje/olja, podobni okolju pri skladišču.",
                "lean_plaintiff": True,
                "notes": "Obtoženec lahko reče, da tam dela ali je šel mimo."
            },
            {
                "id": "E5_ALT_SUSPECT",
                "title": "Alternativni konflikt",
                "public_text": "Priča iz izmene trdi, da se je žrtev isti dan sprla tudi z vodjo izmene zaradi odpovedi.",
                "lean_plaintiff": False,
                "notes": "Daje obtožencu smer za preusmerjanje suma."
            },
            {
                "id": "E6_BAR_ALIBI",
                "title": "Alibi iz bara",
                "public_text": "Natakarica v baru 'Kovač' približno potrdi, da je nekdo naročil pivo okoli 21:28.",
                "lean_plaintiff": False,
                "notes": "Ni trdne potrditve (brez računa/kamere), a pomaga obrambi."
            }
        ],

        # -------------------------
        # Questions pool for JUDGE (MVP)
        # -------------------------
        questions_pool=[
            "Kje si bil točno med 21:15 in 21:45? Povej po minutah.",
            "Kaj si mislil s sporočilom 'Danes to rešiva'?",
            "Zakaj so na tvoji jakni sledi olja in rje?",
            "Koga še lahko povežemo s konfliktom z žrtvijo ta dan?",
            "Zakaj je tvoj alibi tako nejasen? Imaš karkoli konkretnega (račun, pričo)?"
        ]
    )
]


def get_case(case_id: str) -> CasePack:
    for c in CASES:
        if c.case_id == case_id:
            return c
    raise KeyError(f"Unknown case_id: {case_id}")


def get_random_case() -> CasePack:
    return random.choice(CASES)


def case_view_for_role(case_pack: CasePack, role: RoleName) -> Dict:
    """
    Vrne 'view' za določen role. Truth ostane skrit.
    """
    if role == "JUDGE":
        return {
            "case_id": case_pack.case_id,
            "title": case_pack.title,
            "public_summary": case_pack.public_summary,
            "questions_pool": case_pack.questions_pool,
        }
    if role == "PLAINTIFF":
        return {
            "case_id": case_pack.case_id,
            "title": case_pack.title,
            "public_summary": case_pack.public_summary,
            "private": case_pack.plaintiff_private,
        }
    if role == "DEFENDANT":
        return {
            "case_id": case_pack.case_id,
            "title": case_pack.title,
            "public_summary": case_pack.public_summary,
            "private": case_pack.defendant_private,
        }
    raise ValueError("Invalid role")