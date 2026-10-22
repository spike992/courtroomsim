# cases.py
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Literal, Optional
import random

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
        # PROSECUTOR VIEW (PRIVATE)
        # -------------------------
        prosecutor_private={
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
                "lean_prosecutor": True,
                "notes": "Leaves at most 1 minute at the bar if the alibi is true. Strong timeline pressure."
            },
            {
                "id": "E2_TEXT_MESSAGE",
                "title": "Text Message - 20:55",
                "public_text": (
                    "At 20:55, Dean V. sent Marcus K. the message: 'We're settling this tonight.' "
                    "Marcus did not reply."
                ),
                "lean_prosecutor": True,
                "notes": "Prosecution frames as a threat. Defense frames as a reference to agreeing on a debt repayment."
            },
            {
                "id": "E3_ID_BADGE",
                "title": "Employee ID Badge at Scene",
                "public_text": (
                    "Dean V.'s NordSteel employee ID badge was recovered 2 meters from the victim's body. "
                    "The badge clip shows signs of wear."
                ),
                "lean_prosecutor": True,
                "notes": "Most physically damning evidence. Defense will argue it fell during an earlier smoke break on the lot."
            },
            {
                "id": "E4_SECURITY_WITNESS",
                "title": "Security Guard Testimony",
                "public_text": (
                    "On-duty security guard Gary M. states he heard raised voices near Warehouse B around 21:25. "
                    "He described one voice as 'similar to Dean's' but admitted it was dark and he was approximately 40 meters away."
                ),
                "lean_prosecutor": True,
                "notes": "Unreliable on specifics but places a confrontation in the right location and time window."
            },
            {
                "id": "E5_JACKET_TRACES",
                "title": "Rust and Oil Residue - Defendant's Jacket",
                "public_text": (
                    "Trace analysis found rust and industrial oil residue on the right sleeve of Dean V.'s jacket, "
                    "chemically consistent with the storage environment near Warehouse B."
                ),
                "lean_prosecutor": True,
                "notes": "Defense can argue he works near that area daily. Prosecution can argue concentration of traces."
            },
            {
                "id": "E6_BROKEN_PHONE",
                "title": "Victim's Broken Phone",
                "public_text": (
                    "The victim's phone was found shattered 4 meters from the body. "
                    "Last outgoing call attempt was at 21:22 - call failed to connect."
                ),
                "lean_prosecutor": True,
                "notes": "Suggests victim tried to call for help or contact someone. Call logs may reveal more."
            },
            {
                "id": "E7_BAR_ALIBI",
                "title": "Bartender Statement - The Anvil",
                "public_text": (
                    "Bartender Lisa D. states she 'thinks' she served a Pilsner to a man matching Dean's general description "
                    "sometime between 21:15 and 21:40, but cannot confirm the exact time, the face, or the name."
                ),
                "lean_prosecutor": False,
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
                "lean_prosecutor": False,
                "notes": "Gives the defense an alternate suspect with a documented motive. Does not confirm Ray's guilt."
            },
            {
                "id": "E9_SUPERVISOR_CCTV",
                "title": "Shift Supervisor CCTV Confirmation",
                "public_text": (
                    "Internal CCTV confirms Ray T. (shift supervisor) was inside the main building continuously "
                    "from 21:05 until at least 21:50, with no gap in coverage."
                ),
                "lean_prosecutor": True,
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
                "lean_prosecutor": True,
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
            "PROSECUTOR": [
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
    ),

    # =============================================================
    # CASE 2 — The Meridian Gallery Theft   (truth: NOT_GUILTY)
    # =============================================================
    CasePack(
        case_id="THEFT_002_MERIDIAN",
        title="The Meridian Gallery Theft",
        truth="NOT_GUILTY",
        truth_explanation=(
            "Elena R. did not take the painting. The curator, Victor Hale, disabled the alarm "
            "himself and removed 'The Blue Hour' during the gala to collect the inflated insurance "
            "payout - the gallery was months behind on rent and the piece had been quietly re-insured "
            "at triple its value six weeks earlier. Elena left genuinely ill with a migraine; her "
            "keycard was cloned. The loading-dock glove and the disarmed alarm point to inside access, "
            "but Victor was the only person issued the new alarm code installed that week."
        ),

        public_summary={
            "charge": "Grand theft of a high-value artwork",
            "location": "Meridian Gallery, main hall, during the spring donors' gala",
            "date": "Saturday, March 2nd",
            "time_window": "Alarm offline 20:41 - 21:16; theft discovered 21:20",
            "victim": {
                "name": "Meridian Gallery",
                "item": "'The Blue Hour', oil on canvas, insured at $480,000",
                "note": "A privately owned gallery hosting its annual donors' gala"
            },
            "defendant": {
                "name": "Elena R.",
                "age": 28,
                "occupation": "Gallery assistant, employed 2 years",
                "relationship_to_gallery": "Held floor keys; on the roster the night of the gala"
            },
            "timeline": [
                "19:30 - Gala opens; roughly 60 donors and staff present.",
                "20:35 - Elena clocks out early, telling the front desk she has a migraine.",
                "20:41 - Alarm system is disarmed using Elena's keycard credentials.",
                "21:00 - A donor notices a figure near the main-hall partition.",
                "21:16 - Alarm log shows the system re-armed.",
                "21:20 - Staff discover 'The Blue Hour' missing from its frame during a toast.",
                "21:40 - Police arrive; rear loading door found unlocked, no forced entry."
            ],
            "physical_scene": [
                "Empty frame left hanging on the wall, cleanly removed.",
                "A single black glove (size M) dropped by the loading dock.",
                "Rear loading door unlocked; no sign of a break-in anywhere.",
                "No painting recovered from any staff member or vehicle that night."
            ],
            "known_witnesses": [
                "Front-desk guard (logged staff in and out).",
                "A gala donor (saw a figure near the hall).",
                "The taxi driver who took Elena home."
            ],
        },

        prosecutor_private={
            "narrative": (
                "Elena had the keys, the layout, and she left minutes before the alarm went dark - "
                "using her own credentials. She is overdrawn at the bank. Access plus opportunity plus "
                "a convenient 'migraine' at exactly the right moment. Keep the court on the keycard log; "
                "it is the spine of your case."
            ),
            "key_attacks": [
                "The timing: she clocks out at 20:35 and her card disarms the alarm at 20:41. Six minutes. Make her account for every one of them.",
                "The migraine is awfully convenient - no doctor, no proof, just her word that she had to leave right then.",
                "She knew the building blind: where the painting hung, where the loading door was, how the alarm worked.",
                "Her finances are underwater. Motive doesn't have to be greed - desperation will do."
            ],
            "evidence_strategy": "Open on E1 (keycard log), reinforce with E2 (glove) and E3 (early exit). Hold E7 (her debts) for motive near the end.",
            "weaknesses_to_watch": [
                "No painting was ever found on her - don't claim she walked out with it under her arm.",
                "The alarm code was changed days before; if the defense proves she didn't have it, the keycard story weakens.",
                "The donor's 'tall figure' doesn't match her height - steer away from eyewitness description."
            ]
        },

        defendant_private={
            "narrative": (
                "You left with a blinding migraine, took a cab home, and found out about the theft the "
                "next morning like everyone else. Your keycard must have been cloned - the whole system "
                "was overhauled days earlier and only senior curators got the new code. You are being "
                "set up because you are the easy answer: junior, in debt, gone early."
            ),
            "alibi": {
                "claim": "Left at 20:35, took a taxi, home by roughly 21:05.",
                "support": "A taxi app receipt shows the ride from the gallery to your neighborhood.",
                "weakness": "The cab dropped you two blocks from your door; there's no camera on your building.",
                "how_to_use": "Lean on the receipt's timestamps - you were across town while the alarm was down."
            },
            "alternate_suspect": {
                "name": "Victor Hale, curator",
                "motive": "The gallery is four months behind on rent, and he re-insured 'The Blue Hour' at triple its value six weeks ago.",
                "hint": "Victor was the only name on the February 26th list that received the new alarm code.",
                "weakness": "You can't put him in the hall - you can only show he had the means and the motive."
            },
            "strategy_hints": [
                "Keycards get cloned - the gallery reported two copied cards just last year.",
                "You never received the new alarm code; senior staff did. Make the prosecution prove you had it.",
                "The glove isn't yours - demand a DNA match before they lean on it.",
                "Burden of proof: they have a log and a hunch, not a painting and not a witness who saw you take it."
            ]
        },

        evidence_cards=[
            {
                "id": "E1_KEYCARD_LOG",
                "title": "Keycard Log - Alarm Disarm",
                "public_text": "The alarm system was disarmed at 20:41 using Elena R.'s keycard credentials, and re-armed at 21:16.",
                "lean_prosecutor": True,
                "notes": "Spine of the prosecution case. Defense will argue the card was cloned."
            },
            {
                "id": "E2_GLOVE",
                "title": "Black Glove at Loading Dock",
                "public_text": "A single black glove, size M, was found dropped beside the unlocked rear loading door.",
                "lean_prosecutor": True,
                "notes": "No DNA match has been confirmed. Suggestive, not conclusive."
            },
            {
                "id": "E3_EARLY_EXIT",
                "title": "Early Departure",
                "public_text": "Elena clocked out at 20:35, six minutes before the alarm was disarmed, citing a migraine.",
                "lean_prosecutor": True,
                "notes": "Timing is damning on its face; the migraine is unverified."
            },
            {
                "id": "E4_TAXI_RECEIPT",
                "title": "Taxi App Receipt",
                "public_text": "A ride-hailing receipt shows a trip starting outside the gallery at 20:38 and ending in Elena's neighborhood at 21:04.",
                "lean_prosecutor": False,
                "notes": "Supports the alibi, though the drop-off was two blocks from her home."
            },
            {
                "id": "E5_INSURANCE_REVALUE",
                "title": "Insurance Re-valuation",
                "public_text": "'The Blue Hour' was re-insured at $480,000 six weeks before the gala, up from a prior value of $150,000.",
                "lean_prosecutor": False,
                "notes": "Points to a financial motive for the gallery itself, not the assistant."
            },
            {
                "id": "E6_ALARM_CODE",
                "title": "Alarm Code Change",
                "public_text": "The alarm was re-coded on February 26th. The distribution list shows only senior curators received the new code; Elena is not on it.",
                "lean_prosecutor": False,
                "notes": "Undercuts the idea that Elena could have disarmed the system knowingly."
            },
            {
                "id": "E7_FINANCES",
                "title": "Bank Records",
                "public_text": "Elena is overdrawn by several hundred dollars and has missed two small loan payments.",
                "lean_prosecutor": True,
                "notes": "Motive by desperation - but no large deposit ever appeared in her accounts."
            },
            {
                "id": "E8_DONOR_SIGHTING",
                "title": "Donor Sighting",
                "public_text": "A donor reported seeing a 'tall figure in a dark coat' near the main hall around 21:00.",
                "lean_prosecutor": False,
                "notes": "Elena is 5'4\". The description doesn't fit her."
            }
        ],

        questions_pool=[
            "Why did you leave the gala so suddenly at 20:35?",
            "Your keycard disarmed the alarm at 20:41 - six minutes after you say you left. Explain that.",
            "Who else had access to the new alarm code installed that week?",
            "Can anyone confirm you arrived home when you say you did?",
            "Is the glove found at the loading dock yours?",
            "Were you aware the painting had been re-insured for three times its value?",
            "You're overdrawn at the bank - did money pressure play any part in this?",
            "Why would the curator stage the theft of his own gallery's painting?"
        ],

        witnesses={
            "PROSECUTOR": [
                {
                    "id": "W_P1",
                    "name": "Dmitri K. - Front Desk Guard",
                    "description": "Logged staff in and out of the gallery the night of the gala.",
                    "questions": [
                        {
                            "id": "W_P1_Q1",
                            "text": "Did Elena leave earlier than usual that night?",
                            "pro": "Much earlier - practically ran out at twenty-five to nine and barely signed the book. Not like her at all.",
                            "anti": "She left early, yes, but she looked genuinely ill - grey in the face. I even offered to call her a cab."
                        },
                        {
                            "id": "W_P1_Q2",
                            "text": "Who had access to the main hall during the gala?",
                            "pro": "Only staff with floor keys, and Elena was the one assistant on the roster carrying hall keys that night.",
                            "anti": "Half the senior staff came and went through the back all evening. It was chaos - I couldn't track everyone."
                        },
                        {
                            "id": "W_P1_Q3",
                            "text": "Whose credentials disarmed the alarm?",
                            "pro": "Hers. The log is black and white - her card, 20:41. No ambiguity.",
                            "anti": "Her card number, yes - but those cards get cloned. We had two reported copied just last year."
                        },
                    ],
                },
                {
                    "id": "W_P2",
                    "name": "Margot V. - Gala Donor",
                    "description": "Stood near the main-hall entrance during the evening's toast.",
                    "questions": [
                        {
                            "id": "W_P2_Q1",
                            "text": "Did you see anyone near the painting before it went missing?",
                            "pro": "A figure slipped behind the partition by 'The Blue Hour' just before nine, moving like they knew exactly where to go.",
                            "anti": "I saw someone, but it was dim and I'd had two glasses of champagne. I couldn't tell you man or woman."
                        },
                        {
                            "id": "W_P2_Q2",
                            "text": "Can you describe the person you saw?",
                            "pro": "Dark coat, quick on their feet - someone comfortable in that building.",
                            "anti": "Tall - taller than me, and I'm five foot nine. That's the one thing I'd swear to, and it's not her."
                        },
                        {
                            "id": "W_P2_Q3",
                            "text": "Was Elena still at the gala when you saw this?",
                            "pro": "I thought I'd seen her only minutes before, so yes, I believe she was.",
                            "anti": "No - word had gone round she'd left sick by then. So it can't have been her, can it?"
                        },
                    ],
                },
                {
                    "id": "W_P3",
                    "name": "Priya N. - Insurance Assessor",
                    "description": "Assessing the Meridian Gallery's claim on the stolen painting.",
                    "questions": [
                        {
                            "id": "W_P3_Q1",
                            "text": "Was this the work of someone with inside access?",
                            "pro": "Without question. No forced entry, alarm disarmed with a valid card - an insider. Elena fits that profile.",
                            "anti": "Inside access, yes - but that points to whoever held the new alarm code, and that was never a junior assistant."
                        },
                        {
                            "id": "W_P3_Q2",
                            "text": "Is there anything unusual about the gallery's policy?",
                            "pro": "Nothing bearing on who took it - the policy terms are standard.",
                            "anti": "The piece was re-insured at triple its value six weeks ago. That makes an assessor nervous about the owner, not the staff."
                        },
                        {
                            "id": "W_P3_Q3",
                            "text": "Does the evidence point to the defendant?",
                            "pro": "Her card, her access, her early exit - it all lines up against her.",
                            "anti": "It lines up a little too neatly. In my experience, when it's this tidy, someone wanted it to look like the assistant."
                        },
                    ],
                },
            ],
            "DEFENDANT": [
                {
                    "id": "W_D1",
                    "name": "Omar F. - Taxi Driver",
                    "description": "Drove a fare from the gallery the night of the gala.",
                    "questions": [
                        {
                            "id": "W_D1_Q1",
                            "text": "Did you drive the defendant home that night?",
                            "pro": "Picked her up outside the gallery at twenty to nine. She could barely keep her eyes open, poor thing.",
                            "anti": "I drove someone from that address, but we take dozens of fares a night. I couldn't pick her face out of a crowd."
                        },
                        {
                            "id": "W_D1_Q2",
                            "text": "What time did you drop her off?",
                            "pro": "Just after nine, near her flat - the app logs it. She was across town when that painting walked out.",
                            "anti": "The app says the ride ended, but she asked to be let out two streets early. Where she went after, I couldn't say."
                        },
                        {
                            "id": "W_D1_Q3",
                            "text": "What state was she in?",
                            "pro": "Genuinely sick - holding her head, asked me to switch the radio off. Nobody fakes that.",
                            "anti": "Quiet. Tired, maybe. I honestly didn't think much of it either way."
                        },
                    ],
                },
                {
                    "id": "W_D2",
                    "name": "Claire M. - Coworker",
                    "description": "Fellow gallery assistant who worked the gala.",
                    "questions": [
                        {
                            "id": "W_D2_Q1",
                            "text": "Did Elena have the new alarm code?",
                            "pro": "No chance. Only the senior curators got it after the February overhaul - we assistants were shut out and we complained about it.",
                            "anti": "I'm not certain. Codes have a way of getting passed around - maybe she picked it up somewhere."
                        },
                        {
                            "id": "W_D2_Q2",
                            "text": "How did Elena seem that evening?",
                            "pro": "Wiped out all night - said her head was splitting, went home white as a sheet.",
                            "anti": "Normal enough, I suppose. I was rushed off my feet - I didn't really watch her."
                        },
                        {
                            "id": "W_D2_Q3",
                            "text": "Do you know anyone with a reason to stage this?",
                            "pro": "Victor's been panicking about the gallery's money for months. He re-insured half the collection in January.",
                            "anti": "Everyone loved that painting. I can't imagine who'd want it gone - least of all the curator."
                        },
                    ],
                },
                {
                    "id": "W_D3",
                    "name": "Nadia S. - Elena's Flatmate",
                    "description": "Shares a flat with the defendant.",
                    "questions": [
                        {
                            "id": "W_D3_Q1",
                            "text": "What time did Elena get home?",
                            "pro": "Just after nine - I heard the door, she went straight to bed with a migraine and I made her tea.",
                            "anti": "I was asleep by half eight. I honestly couldn't tell you when she came in."
                        },
                        {
                            "id": "W_D3_Q2",
                            "text": "Could money troubles have driven her to this?",
                            "pro": "Never. She'd sooner skip meals than take what isn't hers - that's just who she is.",
                            "anti": "She's been stressed about rent, I'll admit. We both have. Times are hard."
                        },
                        {
                            "id": "W_D3_Q3",
                            "text": "Did she say anything about the gala when she got home?",
                            "pro": "Only that she felt awful and had to leave. She was shocked when the police came the next day.",
                            "anti": "She didn't say much at all. Went straight to her room and shut the door."
                        },
                    ],
                },
            ],
        },
    ),

    # =============================================================
    # CASE 3 — The Kessler Dinner Poisoning   (truth: GUILTY)
    # =============================================================
    CasePack(
        case_id="MURDER_003_KESSLER",
        title="The Kessler Dinner Poisoning",
        truth="GUILTY",
        truth_explanation=(
            "Daniel Kessler poisoned his business partner, Arthur Vance, slipping a lethal dose of a "
            "digitalis-class cardiac drug into his wine at the dinner party. Daniel was three weeks from "
            "being bought out of the firm they founded together; Arthur's death voided the buyout and "
            "handed Daniel sole control under their partnership clause. He had access to the drug (his "
            "mother's prescription, kept in the kitchen), personally poured and carried Arthur's glass, "
            "and the deleted search history seals it. The ex-wife and the chef disliked Arthur, but "
            "neither had access to both the drug and the glass."
        ),

        public_summary={
            "charge": "Murder by poisoning",
            "location": "The Kessler residence, a private dinner party in the dining room",
            "date": "Friday, October 11th",
            "time_window": "Wine poured ~20:15; victim collapsed 21:50",
            "victim": {
                "name": "Arthur Vance",
                "age": 57,
                "occupation": "Co-founder of the design firm Vance & Kessler",
                "relationships": "A vicious recent divorce; mounting friction with his business partner"
            },
            "defendant": {
                "name": "Daniel Kessler",
                "age": 49,
                "occupation": "Co-founder of Vance & Kessler; host of the dinner",
                "relationship_to_victim": "Business partner of 25 years; weeks from being bought out"
            },
            "timeline": [
                "19:30 - Six guests arrive for dinner at the Kessler home.",
                "20:15 - Daniel pours the wine himself at the sideboard.",
                "20:30 - Dinner is served.",
                "21:30 - Arthur complains of nausea and a racing heart.",
                "21:50 - Arthur collapses at the table.",
                "22:25 - Paramedics pronounce Arthur dead at the scene.",
                "Next day - Toxicology finds a fatal level of a digitalis-class drug."
            ],
            "physical_scene": [
                "Arthur's wine glass shows heavy drug residue; other glasses had been cleared and washed.",
                "A pill organizer belonging to Daniel's mother sits by the kitchen kettle.",
                "No forced entry and no disturbance - a quiet dinner among acquaintances.",
                "The victim had a known heart condition and took his own medication."
            ],
            "known_witnesses": [
                "The chef who catered the dinner.",
                "A dinner guest seated across from the victim.",
                "Daniel's mother, whose prescription matched the poison."
            ],
        },

        prosecutor_private={
            "narrative": (
                "Daniel faced being forced out and bought off in three weeks. Arthur's death flipped the "
                "firm entirely to him. The drug was in his house, he poured every glass himself, and he "
                "carried Arthur's over personally. Motive, means, and opportunity sit in one man's hands. "
                "Build it in that order and don't let him hide behind 25 years of friendship."
            ),
            "key_attacks": [
                "The buyout clause: in three weeks Daniel loses the company; Arthur dies and Daniel owns it outright. That's the motive.",
                "The drug is his mother's prescription, kept in his kitchen where he cooks daily. He knew exactly where it was.",
                "He poured and carried Arthur's glass himself - witnesses noticed because it was unusual.",
                "Someone searched 'digitalis overdose' on the home computer days before and deleted it. Ask him who."
            ],
            "evidence_strategy": "Lead with E2 (buyout motive), then E3 (the drug), then E4 (he poured the glass). Finish on E5 (the search history).",
            "weaknesses_to_watch": [
                "Others disliked Arthur - don't pretend Daniel is the only person with a grudge.",
                "The pills were accessible to every guest; concede that and pivot to who had motive.",
                "No one saw him drop anything into the glass. Keep it circumstantial but airtight."
            ]
        },

        defendant_private={
            "narrative": (
                "Arthur was your friend of 25 years. The business was strained, yes, but you'd have "
                "walked away from the buyout wealthy, not ruined. Anyone at that table could have reached "
                "the kitchen, and your mother's pills sat in plain sight by the kettle. Marion, his "
                "ex-wife, loathed him and was fighting him over alimony - and she was seen near the kitchen."
            ),
            "alternate_suspect": {
                "name": "Marion Vance, the ex-wife",
                "motive": "A bitter divorce; Arthur was moving to cut her alimony.",
                "hint": "She was seen stepping out toward the kitchen before dinner, and she had used the family computer on a past visit.",
                "weakness": "You can't show she knew the pills were there or how much would be fatal."
            },
            "strategy_hints": [
                "The pills sat in an open kitchen all evening - every guest and the chef passed through.",
                "You poured wine for everyone, not just Arthur. Handling his glass proves nothing sinister.",
                "The search was on a shared family computer that four people use, Marion included.",
                "Arthur had a heart condition and medicated himself - a fatal dosing accident isn't impossible.",
                "Twenty-five years of partnership. Reasonable doubt is on your side if you keep your composure."
            ]
        },

        evidence_cards=[
            {
                "id": "E1_TOXICOLOGY",
                "title": "Toxicology Report",
                "public_text": "Arthur's blood and the residue in his wine glass contained a fatal level of a digitalis-class cardiac drug.",
                "lean_prosecutor": True,
                "notes": "Establishes that this was poisoning - but not, by itself, by whom."
            },
            {
                "id": "E2_BUYOUT_CLAUSE",
                "title": "Partnership Buyout Clause",
                "public_text": "Daniel was to be bought out of the firm in three weeks. Arthur's death voided the buyout and returned full control to Daniel.",
                "lean_prosecutor": True,
                "notes": "The central motive - from pushed-out to sole owner overnight."
            },
            {
                "id": "E3_THE_PILLS",
                "title": "The Prescription",
                "public_text": "The drug that killed Arthur matches the prescription of Daniel's mother, kept in a pill organizer in the kitchen.",
                "lean_prosecutor": True,
                "notes": "Means - though the kitchen was accessible to every guest."
            },
            {
                "id": "E4_POURED_GLASSES",
                "title": "Who Poured the Wine",
                "public_text": "Several guests recall Daniel pouring the wine himself and carrying Arthur's glass to him personally.",
                "lean_prosecutor": True,
                "notes": "Opportunity - but he poured for the whole table, not only Arthur."
            },
            {
                "id": "E5_SEARCH_HISTORY",
                "title": "Deleted Search History",
                "public_text": "The home computer shows deleted searches for 'digitalis overdose symptoms' dated days before the dinner.",
                "lean_prosecutor": True,
                "notes": "Damning in intent - but the computer is shared and authorship is unproven."
            },
            {
                "id": "E6_SHARED_COMPUTER",
                "title": "Shared Family Computer",
                "public_text": "Four people use the home computer, including Arthur's ex-wife during past visits to the house.",
                "lean_prosecutor": False,
                "notes": "Muddies the search-history evidence considerably."
            },
            {
                "id": "E7_CHEF_GRIEVANCE",
                "title": "The Chef's Grievance",
                "public_text": "The caterer, Louis P., was once dismissed from a restaurant venture Arthur backed.",
                "lean_prosecutor": False,
                "notes": "An alternate motive - but Louis had no access to the specific drug."
            },
            {
                "id": "E8_EXWIFE_SIGHTING",
                "title": "Ex-Wife Near the Kitchen",
                "public_text": "Marion Vance was seen stepping out toward the kitchen in the period before dinner was served.",
                "lean_prosecutor": False,
                "notes": "Opportunity for an alternate suspect; no evidence she knew of the pills."
            }
        ],

        questions_pool=[
            "You poured the wine that evening - did you hand Arthur his glass personally?",
            "The drug that killed Arthur was your mother's prescription. Who had access to it?",
            "In three weeks you were to be bought out. How did Arthur's death change that for you?",
            "Someone searched 'digitalis overdose' on your home computer. Was it you?",
            "You've pointed at Marion - what makes you think she could have obtained this drug?",
            "When Arthur first felt unwell at 21:30, what did you do?",
            "If the wine came from one shared bottle, why did no other guest fall ill?",
            "Twenty-five years as partners - why should the court believe you would harm him?"
        ],

        witnesses={
            "PROSECUTOR": [
                {
                    "id": "W_P1",
                    "name": "Louis P. - The Chef",
                    "description": "Catered the dinner and moved in and out of the kitchen all evening.",
                    "questions": [
                        {
                            "id": "W_P1_Q1",
                            "text": "Who had access to the kitchen where the pills were kept?",
                            "pro": "Daniel, mostly. He kept wandering in to 'check on things' - stood right by his mother's pill box more than once.",
                            "anti": "Everyone, frankly. Guests drifted in for water, the ex-wife included. It was open-plan - no privacy at all."
                        },
                        {
                            "id": "W_P1_Q2",
                            "text": "Who poured and carried the wine?",
                            "pro": "Daniel insisted on pouring every glass, and he carried Arthur's over himself. I noticed because it was unusual.",
                            "anti": "I poured a couple myself when he was busy, and the glasses sat unattended on the sideboard for a good while."
                        },
                        {
                            "id": "W_P1_Q3",
                            "text": "Did you notice anything odd about Daniel that night?",
                            "pro": "He was jumpy, kept watching Arthur. When Arthur got sick he didn't look surprised - he looked ready.",
                            "anti": "He was a nervous host, that's all. Plenty of people are. I wouldn't read murder into a bit of fidgeting."
                        },
                    ],
                },
                {
                    "id": "W_P2",
                    "name": "Dr. Hannah R. - Toxicologist",
                    "description": "Analyzed the blood and glass samples from the scene.",
                    "questions": [
                        {
                            "id": "W_P2_Q1",
                            "text": "What killed Arthur Vance?",
                            "pro": "A massive dose of a digitalis-class drug - the very class of that prescription in the house. No accident.",
                            "anti": "A cardiac glycoside, yes. But Arthur had a genuine heart condition and took medication - dosing errors do happen."
                        },
                        {
                            "id": "W_P2_Q2",
                            "text": "Could this have been accidental or self-administered?",
                            "pro": "Not at this level - several times a therapeutic dose, all at once. Someone put it in that glass.",
                            "anti": "I can't rule out that he took too much of his own medicine. The science tells me how he died, not who did it."
                        },
                        {
                            "id": "W_P2_Q3",
                            "text": "Was the drug in Arthur's glass specifically?",
                            "pro": "Heavy residue in his glass and none in the others. It was meant for him alone.",
                            "anti": "His was the only glass left to test - the rest had been cleared and washed. I've nothing to compare it to."
                        },
                    ],
                },
                {
                    "id": "W_P3",
                    "name": "Greg T. - Business Advisor",
                    "description": "Handled the buyout negotiations for the firm.",
                    "questions": [
                        {
                            "id": "W_P3_Q1",
                            "text": "What was Daniel's position before Arthur died?",
                            "pro": "Finished. Arthur had the votes to buy him out in three weeks - Daniel was about to lose everything he built.",
                            "anti": "Under pressure, yes, but the terms were generous. He'd have walked away wealthy, not ruined."
                        },
                        {
                            "id": "W_P3_Q2",
                            "text": "What happened to control of the firm when Arthur died?",
                            "pro": "It reverted entirely to Daniel - overnight, from pushed-out to sole owner. That's a motive worth a fortune.",
                            "anti": "Control reverted to him, but so did the debts and the mess. Plenty of people inherit a company they'd rather not."
                        },
                        {
                            "id": "W_P3_Q3",
                            "text": "Did Daniel ever express hostility toward Arthur?",
                            "pro": "Weeks before, he told me 'Arthur will get what's coming to him.' I never dreamed he meant this.",
                            "anti": "They argued like any partners, but I never once heard a threat. Underneath it, they were friends."
                        },
                    ],
                },
            ],
            "DEFENDANT": [
                {
                    "id": "W_D1",
                    "name": "Eleanor K. - Daniel's Mother",
                    "description": "Lives with Daniel; the matching prescription was hers.",
                    "questions": [
                        {
                            "id": "W_D1_Q1",
                            "text": "Who could get to your pills in the kitchen?",
                            "pro": "Anyone at all - I leave them by the kettle. That ex-wife of Arthur's was poking about in there before dinner, I saw her.",
                            "anti": "They sit in the kitchen where Daniel cooks every day. He knew exactly where they were, I'll grant you that."
                        },
                        {
                            "id": "W_D1_Q2",
                            "text": "What is your son's relationship with Arthur like?",
                            "pro": "Like brothers for 25 years. Daniel wept when Arthur died - you can't fake a grief like that.",
                            "anti": "They'd been tense this past month, over the business. I heard raised voices more than once."
                        },
                        {
                            "id": "W_D1_Q3",
                            "text": "Did the buyout worry Daniel?",
                            "pro": "Not a bit - he kept saying he'd simply start again, that it was only money.",
                            "anti": "He was worried sick. Couldn't sleep. That company was his whole life."
                        },
                    ],
                },
                {
                    "id": "W_D2",
                    "name": "Priya S. - Dinner Guest",
                    "description": "Was seated across the table from the victim.",
                    "questions": [
                        {
                            "id": "W_D2_Q1",
                            "text": "Did you see who handled Arthur's glass?",
                            "pro": "The glasses sat on the sideboard for ages - anyone passing could have touched them. Marion stood right there at one point.",
                            "anti": "Daniel poured them, and now that I think of it, he carried Arthur's glass over to him himself."
                        },
                        {
                            "id": "W_D2_Q2",
                            "text": "Did anyone besides Daniel go into the kitchen?",
                            "pro": "Marion did, twice, and the chef constantly. It was a revolving door all evening.",
                            "anti": "Mostly just Daniel and the chef. The rest of us stayed at the table, really."
                        },
                        {
                            "id": "W_D2_Q3",
                            "text": "How did Daniel react when Arthur collapsed?",
                            "pro": "Frantic - he started CPR, screaming for an ambulance. Genuine panic, no question.",
                            "anti": "Strangely calm, I thought. He just stood there a moment before anyone moved."
                        },
                    ],
                },
                {
                    "id": "W_D3",
                    "name": "Tom H. - Family Friend",
                    "description": "Knew both partners for decades.",
                    "questions": [
                        {
                            "id": "W_D3_Q1",
                            "text": "Did Daniel have reason to harm Arthur?",
                            "pro": "None. They'd shaken hands on Daniel staying as a consultant after the buyout - he had nothing to gain.",
                            "anti": "The business was tearing them apart. I won't pretend money wasn't coming between them."
                        },
                        {
                            "id": "W_D3_Q2",
                            "text": "Who else had a grievance with Arthur?",
                            "pro": "Marion despised him - the divorce was vicious and he was cutting her alimony. Far more reason than Daniel ever had.",
                            "anti": "Arthur rubbed people the wrong way, but a grievance isn't poison. I can't point a finger at anyone."
                        },
                        {
                            "id": "W_D3_Q3",
                            "text": "What about the search on the home computer?",
                            "pro": "That old family computer? Everyone uses it, and Marion was on it last month. It proves nothing about Daniel.",
                            "anti": "It's Daniel's house and Daniel's computer. That one I can't explain away for him."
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


def get_random_case(exclude: Optional[str] = None) -> CasePack:
    pool = [c for c in CASES if c.case_id != exclude]
    if not pool:                       # only one case exists
        pool = CASES
    return random.choice(pool)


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
    if role == "PROSECUTOR":
        return {
            "case_id": case_pack.case_id,
            "title": case_pack.title,
            "public_summary": case_pack.public_summary,
            "private": case_pack.prosecutor_private,
            "witnesses": _strip_witnesses(case_pack.witnesses.get("PROSECUTOR", [])),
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
