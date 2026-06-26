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
    truth: Truth
    truth_explanation: str

    public_summary: Dict
    plaintiff_private: Dict
    defendant_private: Dict

    evidence_cards: List[Dict]
    questions_pool: List[str]


CASES: List[CasePack] = [
    CasePack(
        case_id="MURDER_001_NORDSTEEL",
        title="The NordSteel Parking Lot Murder",
        truth="GUILTY",
        truth_explanation=(
            "After a heated argument about a 1,400-dollar debt, the defendant followed the victim "
            "to the far side of the parking lot near the storage warehouse and attacked him. "
            "The jacket traces, the CCTV gap, and the witness testimony together confirm his presence. "
            "His bar alibi cannot be independently verified — the bartender recalls 'someone' ordering "
            "a beer but cannot confirm the time or the face. The shift supervisor had a motive but "
            "was confirmed on CCTV inside the building until 21:50."
        ),

        # -------------------------
        # JUDGE VIEW (PUBLIC)
        # -------------------------
        public_summary={
            "charge": "First-degree murder following a financial dispute",
            "location": "NordSteel factory parking lot, east wing near Warehouse B",
            "date": "Thursday, November 14th",
            "time_window": "Estimated 21:18 – 21:45",
            "victim": {
                "name": "Marcus K.",
                "age": 34,
                "occupation": "Warehouse operative, employed at NordSteel for 6 years",
                "relationships": "Known to have ongoing disputes with at least two coworkers over money and workplace conduct"
            },
            "defendant": {
                "name": "Dean V.",
                "age": 31,
                "occupation": "Forklift operator, NordSteel — same shift as victim",
                "relationship_to_victim": "Coworkers for 3 years; recent conflict over an unpaid personal loan of $1,400"
            },
            "timeline": [
                "20:55 — Defendant sends victim a text message: 'We're settling this tonight.'",
                "21:10 — End of evening shift. Both men clock out within 4 minutes of each other.",
                "21:18 — CCTV at the main gate captures the defendant exiting toward the east parking lot.",
                "21:41 — Same camera captures the defendant re-entering through the same gate.",
                "21:47 — A passing driver finds the victim unresponsive near Warehouse B and calls emergency services.",
                "22:03 — Police arrive. Victim is pronounced dead at the scene.",
                "22:40 — Defendant is contacted at his apartment. He states he was at 'The Anvil' bar from 21:20 to 21:35."
            ],
            "physical_scene": [
                "Signs of a struggle: scuff marks on asphalt, a broken phone screen 4 meters from the body.",
                "No murder weapon recovered.",
                "Industrial rust and machine oil residue found on victim's right forearm (consistent with Warehouse B environment).",
                "A dropped NordSteel employee ID badge found 2 meters from the body — ID belongs to Dean V."
            ],
            "known_witnesses": [
                "Security guard on duty (heard voices around 21:25).",
                "Coworker from the same shift (aware of the debt conflict).",
                "Bartender at The Anvil bar (uncertain recollection)."
            ],
        },

        # -------------------------
        # PLAINTIFF VIEW (PRIVATE)
        # -------------------------
        plaintiff_private={
            "narrative": (
                "Dean V. had clear motive, opportunity, and his alibi is barely functional. "
                "The CCTV gap places him unaccounted for during the exact window of death. "
                "His dropped ID badge at the scene is the single most damaging piece of physical evidence. "
                "The text message shows premeditation. Your job is to close every escape route the defendant opens."
            ),
            "key_attacks": [
                "The ID badge: it was found 2 meters from the body. His explanation will be that it must have fallen earlier — push back hard. How often do you drop your ID badge on a dark parking lot and not notice?",
                "The CCTV gap: 23 minutes unaccounted for. The bar is an 11-minute walk each way. That leaves 1 minute at the bar. Make the judge do that math.",
                "The text message 'We're settling this tonight' — defendant will claim it means settling a conversation, not a threat. Point out he sent it after his shift was confirmed, knowing Marcus would be in the parking lot.",
                "The security guard heard a voice 'similar to Dean's' at 21:25 near Warehouse B. The defense will attack reliability — reframe it: the guard had worked with Dean for two years. That's not a stranger making a guess.",
                "The alternate suspect (shift supervisor Ray T.) was confirmed inside on CCTV. The defense's alternate theory collapses entirely if you raise this early."
            ],
            "evidence_strategy": "Reveal E1 (CCTV gap) and E2 (text message) first to establish timeline pressure. Save E4 (ID badge) for maximum impact. E5 (supervisor alibi) is your kill shot against the defense's alternate theory.",
            "weaknesses_to_watch": [
                "The murder weapon was never found — don't overreach on cause of death.",
                "The security guard's testimony is shaky on exact times. Don't anchor your whole case to it.",
                "The bartender is genuinely uncertain. If the defense softens her testimony further, don't fight it — the CCTV gap alone is enough."
            ]
        },

        # -------------------------
        # DEFENDANT VIEW (PRIVATE)
        # -------------------------
        defendant_private={
            "narrative": (
                "You did not kill Marcus. Yes, you argued with him — everyone knew about the debt. "
                "Yes, you were in that parking lot. But you left before anything happened. "
                "You went to The Anvil, had a beer, and went home. The prosecution's case is built on "
                "circumstantial evidence and a dropped ID badge that could have come off your jacket at any point during the shift. "
                "Your real strategy is to keep the doubt alive and redirect attention to Ray T., the shift supervisor, "
                "who had a far deeper grudge against Marcus."
            ),
            "alibi": {
                "claim": "Left the parking lot at approximately 21:20, walked to The Anvil bar, ordered a beer, left around 21:35.",
                "support": "The bartender (Lisa) remembers someone ordering a Pilsner around that time. She cannot confirm the exact time or a face.",
                "weakness": "No receipt. The Anvil has no exterior CCTV. Lisa's recollection is vague.",
                "how_to_use": "Don't oversell it. Say: 'Lisa isn't certain of the exact time — but she's not certain it wasn't me either. The burden of proof is on them, not me.'"
            },
            "id_badge_defense": (
                "You work with heavy machinery all shift. Your ID badge clip is worn and has nearly fallen off before. "
                "You walked through that parking lot during the shift for a smoke break around 19:45. "
                "The badge could have fallen then. The prosecution has no timestamp on when it hit the ground."
            ),
            "alternate_suspect": {
                "name": "Ray T., shift supervisor",
                "motive": "Marcus had filed an official HR complaint against Ray two days before the murder, accusing him of falsifying overtime records. Ray stood to lose his position.",
                "hint": "A coworker told you Ray and Marcus had a screaming argument in the break room at 18:30 that same evening.",
                "weakness": "You don't know Ray's CCTV status. Don't claim he definitely did it — just say there are other people with motive the investigation may have overlooked."
            },
            "strategy_hints": [
                "On the text message: 'Settling this' means settling the conversation about the debt — you were going to offer a payment plan. It's not a threat.",
                "On the CCTV gap: The camera only covers the main gate. You could have taken the side path to the street. The prosecution assumes you stayed on the lot — that's an assumption, not a fact.",
                "On the ID badge: you crossed that lot during a smoke break hours earlier. Ask why forensics didn't check for a timestamp on the badge position.",
                "On the security guard: he heard 'a voice similar' to yours — in the dark, 40 meters away. That is not identification.",
                "Keep returning to Ray T. Even if you can't prove it, making the judge unsure is enough."
            ]
        },

        # -------------------------
        # EVIDENCE CARDS
        # -------------------------
        evidence_cards=[
            {
                "id": "E1_CCTV_GAP",
                "title": "CCTV Footage — Main Gate",
                "public_text": (
                    "Security footage shows Dean V. exiting through the main gate at 21:18 "
                    "and re-entering at 21:41 — a gap of 23 minutes. "
                    "The Anvil bar is an 11-minute walk from the gate."
                ),
                "lean_plaintiff": True,
                "notes": "Leaves at most 1 minute at the bar if the alibi is true. Strong timeline pressure."
            },
            {
                "id": "E2_TEXT_MESSAGE",
                "title": "Text Message — 20:55",
                "public_text": (
                    "At 20:55, Dean V. sent Marcus K. the message: 'We're settling this tonight.' "
                    "Marcus did not reply."
                ),
                "lean_plaintiff": True,
                "notes": "Prosecution frames as a threat. Defense frames as a reference to agreeing on a debt repayment."
            },
            {
                "id": "E3_ID_BADGE",
                "title": "Employee ID Badge at Scene",
                "public_text": (
                    "Dean V.'s NordSteel employee ID badge was recovered 2 meters from the victim's body. "
                    "The badge clip shows signs of wear."
                ),
                "lean_plaintiff": True,
                "notes": "Most physically damning evidence. Defense will argue it fell during an earlier smoke break on the lot."
            },
            {
                "id": "E4_SECURITY_WITNESS",
                "title": "Security Guard Testimony",
                "public_text": (
                    "On-duty security guard Gary M. states he heard raised voices near Warehouse B around 21:25. "
                    "He described one voice as 'similar to Dean's' but admitted it was dark and he was approximately 40 meters away."
                ),
                "lean_plaintiff": True,
                "notes": "Unreliable on specifics but places a confrontation in the right location and time window."
            },
            {
                "id": "E5_JACKET_TRACES",
                "title": "Rust and Oil Residue — Defendant's Jacket",
                "public_text": (
                    "Trace analysis found rust and industrial oil residue on the right sleeve of Dean V.'s jacket, "
                    "chemically consistent with the storage environment near Warehouse B."
                ),
                "lean_plaintiff": True,
                "notes": "Defense can argue he works near that area daily. Prosecution can argue concentration of traces."
            },
            {
                "id": "E6_BROKEN_PHONE",
                "title": "Victim's Broken Phone",
                "public_text": (
                    "The victim's phone was found shattered 4 meters from the body. "
                    "Last outgoing call attempt was at 21:22 — call failed to connect."
                ),
                "lean_plaintiff": True,
                "notes": "Suggests victim tried to call for help or contact someone. Call logs may reveal more."
            },
            {
                "id": "E7_BAR_ALIBI",
                "title": "Bartender Statement — The Anvil",
                "public_text": (
                    "Bartender Lisa D. states she 'thinks' she served a Pilsner to a man matching Dean's general description "
                    "sometime between 21:15 and 21:40, but cannot confirm the exact time, the face, or the name."
                ),
                "lean_plaintiff": False,
                "notes": "Vague enough to be near-useless but not dismissible. Defense's only alibi support."
            },
            {
                "id": "E8_SUPERVISOR_CONFLICT",
                "title": "HR Complaint Against Shift Supervisor",
                "public_text": (
                    "Records confirm that Marcus K. filed an HR complaint against shift supervisor Ray T. "
                    "two days before the murder, alleging falsified overtime records. "
                    "A coworker reports a loud argument between Ray and Marcus at 18:30 the same evening."
                ),
                "lean_plaintiff": False,
                "notes": "Gives the defense an alternate suspect with a documented motive. Does not confirm Ray's guilt."
            },
            {
                "id": "E9_SUPERVISOR_CCTV",
                "title": "Shift Supervisor CCTV Confirmation",
                "public_text": (
                    "Internal CCTV confirms Ray T. (shift supervisor) was inside the main building continuously "
                    "from 21:05 until at least 21:50, with no gap in coverage."
                ),
                "lean_plaintiff": True,
                "notes": "Eliminates the alternate suspect. If the defense has been building the Ray T. theory, this collapses it."
            },
            {
                "id": "E10_DEBT_RECORD",
                "title": "Loan Record — Informal Debt",
                "public_text": (
                    "A handwritten note recovered from Marcus K.'s locker confirms Dean V. borrowed $1,400 "
                    "in August, with a written agreement to repay by October 31st — two weeks before the murder. "
                    "No repayment was ever made."
                ),
                "lean_plaintiff": True,
                "notes": "Establishes concrete motive and that the debt dispute was real and documented."
            }
        ],

        # -------------------------
        # Judge questions pool
        # -------------------------
        questions_pool=[
            "Walk me through exactly where you went between 21:18 and 21:41, minute by minute.",
            "What did you mean by 'We're settling this tonight'? Why send that message after your shift ends?",
            "How do you explain your ID badge being found 2 meters from Marcus's body?",
            "The bar is an 11-minute walk each way. Your CCTV gap is 23 minutes. When exactly did you have time to be at The Anvil?",
            "You say the badge fell during a smoke break at 19:45 — did anyone see you on the lot at that time?",
            "The security guard has worked alongside you for two years. Why would he describe a stranger's voice as 'similar to yours'?",
            "You mentioned Ray T. as a possible suspect. Are you aware that CCTV places him inside the building until 21:50?",
            "Marcus tried to make a phone call at 21:22 and it failed. Do you know who he was trying to reach?",
            "If you were only at The Anvil, why did you re-enter through the factory gate at 21:41 instead of going straight home?",
            "The debt was two weeks overdue. Had you and Marcus discussed the repayment at all that day?"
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
