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
    witnesses: Dict[str, List[Dict]]   # role -> list of callable witnesses


CASES: List[CasePack] = [
    CasePack(
        case_id="MURDER_001_NORDSTEEL",
        title="The NordSteel Parking Lot Murder",
        truth="GUILTY",
        truth_explanation=(
            "After a heated argument about a 1,400-dollar debt, the defendant followed the victim "
            "to the far side of the parking lot near the storage warehouse and attacked him. "
            "The jacket traces, the CCTV gap, and the witness testimony together confirm his presence. "
            "His bar alibi cannot be independently verified - the bartender recalls 'someone' ordering "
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
                "occupation": "Forklift operator, NordSteel - same shift as victim",
                "relationship_to_victim": "Coworkers for 3 years; recent conflict over an unpaid personal loan of $1,400"
            },
            "timeline": [
                "20:55 - Defendant sends victim a text message: 'We're settling this tonight.'",
                "21:10 - End of evening shift. Both men clock out within 4 minutes of each other.",
                "21:18 - CCTV at the main gate captures the defendant exiting toward the east parking lot.",
                "21:41 - Same camera captures the defendant re-entering through the same gate.",
                "21:47 - A passing driver finds the victim unresponsive near Warehouse B and calls emergency services.",
                "22:03 - Police arrive. Victim is pronounced dead at the scene.",
                "22:40 - Defendant is contacted at his apartment. He states he was at 'The Anvil' bar from 21:20 to 21:35."
            ],
            "physical_scene": [
                "Signs of a struggle: scuff marks on asphalt, a broken phone screen 4 meters from the body.",
                "No murder weapon recovered.",
                "Industrial rust and machine oil residue found on victim's right forearm (consistent with Warehouse B environment).",
                "A dropped NordSteel employee ID badge found 2 meters from the body - ID belongs to Dean V."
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
                "The ID badge: it was found 2 meters from the body. His explanation will be that it must have fallen earlier - push back hard. How often do you drop your ID badge on a dark parking lot and not notice?",
                "The CCTV gap: 23 minutes unaccounted for. The bar is an 11-minute walk each way. That leaves 1 minute at the bar. Make the judge do that math.",
                "The text message 'We're settling this tonight' - defendant will claim it means settling a conversation, not a threat. Point out he sent it after his shift was confirmed, knowing Marcus would be in the parking lot.",
                "The security guard heard a voice 'similar to Dean's' at 21:25 near Warehouse B. The defense will attack reliability - reframe it: the guard had worked with Dean for two years. That's not a stranger making a guess.",
                "The alternate suspect (shift supervisor Ray T.) was confirmed inside on CCTV. The defense's alternate theory collapses entirely if you raise this early."
            ],
            "evidence_strategy": "Reveal E1 (CCTV gap) and E2 (text message) first to establish timeline pressure. Save E4 (ID badge) for maximum impact. E5 (supervisor alibi) is your kill shot against the defense's alternate theory.",
            "weaknesses_to_watch": [
                "The murder weapon was never found - don't overreach on cause of death.",
                "The security guard's testimony is shaky on exact times. Don't anchor your whole case to it.",
                "The bartender is genuinely uncertain. If the defense softens her testimony further, don't fight it - the CCTV gap alone is enough."
            ]
        },

        # -------------------------
        # DEFENDANT VIEW (PRIVATE)
        # -------------------------
        defendant_private={
            "narrative": (
                "You did not kill Marcus. Yes, you argued with him - everyone knew about the debt. "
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
                "how_to_use": "Don't oversell it. Say: 'Lisa isn't certain of the exact time - but she's not certain it wasn't me either. The burden of proof is on them, not me.'"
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
                "weakness": "You don't know Ray's CCTV status. Don't claim he definitely did it - just say there are other people with motive the investigation may have overlooked."
            },
            "strategy_hints": [
                "On the text message: 'Settling this' means settling the conversation about the debt - you were going to offer a payment plan. It's not a threat.",
                "On the CCTV gap: The camera only covers the main gate. You could have taken the side path to the street. The prosecution assumes you stayed on the lot - that's an assumption, not a fact.",
                "On the ID badge: you crossed that lot during a smoke break hours earlier. Ask why forensics didn't check for a timestamp on the badge position.",
                "On the security guard: he heard 'a voice similar' to yours - in the dark, 40 meters away. That is not identification.",
                "Keep returning to Ray T. Even if you can't prove it, making the judge unsure is enough."
            ]
        },

        # -------------------------
        # EVIDENCE CARDS
        # -------------------------
        evidence_cards=[
            {
                "id": "E1_CCTV_GAP",
                "title": "CCTV Footage - Main Gate",
                "public_text": (
                    "Security footage shows Dean V. exiting through the main gate at 21:18 "
                    "and re-entering at 21:41 - a gap of 23 minutes. "
                    "The Anvil bar is an 11-minute walk from the gate."
                ),
                "lean_plaintiff": True,
                "notes": "Leaves at most 1 minute at the bar if the alibi is true. Strong timeline pressure."
            },
            {
                "id": "E2_TEXT_MESSAGE",
                "title": "Text Message - 20:55",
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
                "title": "Rust and Oil Residue - Defendant's Jacket",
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
                    "Last outgoing call attempt was at 21:22 - call failed to connect."
                ),
                "lean_plaintiff": True,
                "notes": "Suggests victim tried to call for help or contact someone. Call logs may reveal more."
            },
            {
                "id": "E7_BAR_ALIBI",
                "title": "Bartender Statement - The Anvil",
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
                "title": "Loan Record - Informal Debt",
                "public_text": (
                    "A handwritten note recovered from Marcus K.'s locker confirms Dean V. borrowed $1,400 "
                    "in August, with a written agreement to repay by October 31st - two weeks before the murder. "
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
            "You say the badge fell during a smoke break at 19:45 - did anyone see you on the lot at that time?",
            "The security guard has worked alongside you for two years. Why would he describe a stranger's voice as 'similar to yours'?",
            "You mentioned Ray T. as a possible suspect. Are you aware that CCTV places him inside the building until 21:50?",
            "Marcus tried to make a phone call at 21:22 and it failed. Do you know who he was trying to reach?",
            "If you were only at The Anvil, why did you re-enter through the factory gate at 21:41 instead of going straight home?",
            "The debt was two weeks overdue. Had you and Marcus discussed the repayment at all that day?"
        ],

        # -------------------------
        # WITNESSES
        # pro  = answer that HELPS the side that called the witness
        # anti = answer that HURTS the side that called the witness
        # -------------------------
        witnesses={
            "PLAINTIFF": [
                {
                    "id": "W_P1",
                    "name": "Gary M. - Security Guard",
                    "description": "On duty at the gate; heard raised voices near Warehouse B around 21:25.",
                    "questions": [
                        {
                            "id": "W_P1_Q1",
                            "text": "Whose voice did you hear arguing near Warehouse B that night?",
                            "pro": "It was Dean's voice - no question. I've worked next to that man for two years. I'd know it anywhere, even in the dark.",
                            "anti": "It was too dark and too far to be sure. I said it sounded 'similar to Dean's' - I couldn't swear it was him."
                        },
                        {
                            "id": "W_P1_Q2",
                            "text": "How certain are you about the time you heard the argument?",
                            "pro": "I checked my watch on my round - 21:25, right in the window. It lines up exactly with when Marcus was killed.",
                            "anti": "Honestly? Somewhere between nine and half past. I don't log every round, so I can't pin it to the minute."
                        },
                        {
                            "id": "W_P1_Q3",
                            "text": "Did you see anyone leave the east lot afterward?",
                            "pro": "One man walked back toward the main gate right after the shouting stopped. Same build as Dean, same jacket.",
                            "anti": "I didn't see anyone leave. I only heard voices - I never actually laid eyes on a person out there."
                        },
                    ],
                },
                {
                    "id": "W_P2",
                    "name": "Tom R. - Coworker",
                    "description": "Worked the same shift; knew about the $1,400 debt between Dean and Marcus.",
                    "questions": [
                        {
                            "id": "W_P2_Q1",
                            "text": "How would you describe Dean's mood toward Marcus over the debt?",
                            "pro": "He was furious. That week he said Marcus was 'making a fool of him' and it 'had to end.' It was getting ugly.",
                            "anti": "Frustrated, sure, but who wouldn't be? It was just the usual grumbling between mates over money. Nothing scary."
                        },
                        {
                            "id": "W_P2_Q2",
                            "text": "Did Dean ever mention settling things that night?",
                            "pro": "Right before we clocked out he said, 'I'm sorting this with Marcus tonight, one way or another.' Gave me a chill.",
                            "anti": "He said he wanted to talk to Marcus about a payment plan. 'Sort it out,' he said - like grown men, not a threat."
                        },
                        {
                            "id": "W_P2_Q3",
                            "text": "Did you see Dean head toward the east lot after the shift?",
                            "pro": "Yeah - he went out the east side, same direction as Marcus. He didn't go toward the road or the bar.",
                            "anti": "No, I lost track of him at the lockers. I've got no idea which way he actually went once he left."
                        },
                    ],
                },
                {
                    "id": "W_P3",
                    "name": "Lisa D. - Bartender (The Anvil)",
                    "description": "Tends bar at The Anvil, the alibi location. Recollection is vague.",
                    "questions": [
                        {
                            "id": "W_P3_Q1",
                            "text": "Can you confirm Dean was in your bar between 21:20 and 21:35?",
                            "pro": "I really can't. We were slammed. I served a lot of Pilsners that night - I couldn't tell you if one of them was him.",
                            "anti": "There was a man matching his description at the bar around then. I think it was him, for what it's worth."
                        },
                        {
                            "id": "W_P3_Q2",
                            "text": "Do you have any record - a receipt, a tab - of his order?",
                            "pro": "Nothing. He'd have paid cash if he came in, and I keep no camera behind the bar. There's no proof he was ever there.",
                            "anti": "No paper, but I do remember a cash Pilsner around that time. That's the sort of order he'd have made."
                        },
                        {
                            "id": "W_P3_Q3",
                            "text": "Would you stake the man's alibi on your memory of that night?",
                            "pro": "God, no. I wouldn't send anyone to prison on what I remember. It's a blur - I can't be his alibi.",
                            "anti": "I'd say it's more likely than not he was in. I remember the face well enough to lean that way."
                        },
                    ],
                },
            ],
            "DEFENDANT": [
                {
                    "id": "W_D1",
                    "name": "Lisa D. - Bartender (The Anvil)",
                    "description": "Tends bar at The Anvil; may support the alibi that Dean was there at 21:20–21:35.",
                    "questions": [
                        {
                            "id": "W_D1_Q1",
                            "text": "Do you remember serving Dean around 21:20 that night?",
                            "pro": "Yes - a man just like him ordered a Pilsner right around then. I'm fairly sure it was him.",
                            "anti": "I couldn't say. We were packed and I never got a proper look at whoever ordered."
                        },
                        {
                            "id": "W_D1_Q2",
                            "text": "How busy was the bar during that window?",
                            "pro": "Steady but not mad - I had time to actually look at faces. That's why I remember the Pilsner order at all.",
                            "anti": "Absolutely rammed. Heads down, pulling pints non-stop. I barely looked up all night."
                        },
                        {
                            "id": "W_D1_Q3",
                            "text": "Is there any chance the man you served was there closer to 21:20 than 21:40?",
                            "pro": "Now that I think it through - yes, it was early in that rush, closer to twenty past. That fits his story.",
                            "anti": "If anything it was later, near closing on that rush - well after half past. I can't put him at 21:20."
                        },
                    ],
                },
                {
                    "id": "W_D2",
                    "name": "Nina S. - Coworker",
                    "description": "Overheard the break-room argument between Marcus and supervisor Ray T. at 18:30.",
                    "questions": [
                        {
                            "id": "W_D2_Q1",
                            "text": "What did you witness between Marcus and Ray T. that evening?",
                            "pro": "A screaming match in the break room at half six. Ray told Marcus he'd 'regret' the HR complaint. It was frightening.",
                            "anti": "A bit of a heated word, but that's just Ray. They bickered all the time - it blew over in a minute."
                        },
                        {
                            "id": "W_D2_Q2",
                            "text": "Did Ray have reason to want Marcus gone?",
                            "pro": "Marcus's complaint could've cost Ray his job for faking overtime. Ray was terrified of it - everyone knew.",
                            "anti": "Not really. The complaint would've been a slap on the wrist at worst. Ray wasn't losing sleep over it."
                        },
                        {
                            "id": "W_D2_Q3",
                            "text": "In your view, was Dean the sort to hurt anyone?",
                            "pro": "Never. Dean's soft - he'd argue about money all day but he wouldn't raise a hand to a soul.",
                            "anti": "I don't really know him well enough to say. I keep to my own shift - I can't speak to what he'd do."
                        },
                    ],
                },
                {
                    "id": "W_D3",
                    "name": "Paul H. - Neighbor",
                    "description": "Lives on Dean's street; claims to have seen him walking home that evening.",
                    "questions": [
                        {
                            "id": "W_D3_Q1",
                            "text": "Did you see Dean on the night of the 14th?",
                            "pro": "I saw him walking up our street toward his flat, calm as anything, not long after half nine. Nothing off about him.",
                            "anti": "I saw someone who might've been him, but it was dark and I was watching telly. I wouldn't swear to the night."
                        },
                        {
                            "id": "W_D3_Q2",
                            "text": "How did he seem - rushed, agitated, anything unusual?",
                            "pro": "Completely normal. Strolling, hands in pockets. Not a man who'd just been in a fight - no blood, no panic.",
                            "anti": "I couldn't tell you. I only caught a glimpse through the curtains. He could've been anyone in a work jacket."
                        },
                        {
                            "id": "W_D3_Q3",
                            "text": "Are you sure about the time you saw him?",
                            "pro": "My programme had just started - 21:35 on the dot. So it was right when he says he left the bar. It fits.",
                            "anti": "Not really. Could've been half nine, could've been later. I wasn't watching the clock."
                        },
                    ],
                },
            ],
        },
    )
]


def get_case(case_id: str) -> CasePack:
    for c in CASES:
        if c.case_id == case_id:
            return c
    raise KeyError(f"Unknown case_id: {case_id}")


def get_random_case() -> CasePack:
    return random.choice(CASES)


def _strip_witnesses(witnesses: List[Dict]) -> List[Dict]:
    """Return the callable roster for a side WITHOUT the pro/anti answers.

    Clients must never see the authored responses - the server rolls and reveals
    them one at a time so the bias outcome can't be reverse-engineered.
    """
    stripped = []
    for w in witnesses:
        stripped.append({
            "id": w["id"],
            "name": w["name"],
            "description": w.get("description", ""),
            "questions": [{"id": q["id"], "text": q["text"]} for q in w["questions"]],
        })
    return stripped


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
            "witnesses": _strip_witnesses(case_pack.witnesses.get("PLAINTIFF", [])),
        }
    if role == "DEFENDANT":
        return {
            "case_id": case_pack.case_id,
            "title": case_pack.title,
            "public_summary": case_pack.public_summary,
            "private": case_pack.defendant_private,
            "witnesses": _strip_witnesses(case_pack.witnesses.get("DEFENDANT", [])),
        }
    raise ValueError("Invalid role")


def get_witness(case_pack: CasePack, role: str, witness_id: str) -> Optional[Dict]:
    """Full witness dict (with pro/anti answers) for a given side, or None."""
    for w in case_pack.witnesses.get(role, []):
        if w["id"] == witness_id:
            return w
    return None
