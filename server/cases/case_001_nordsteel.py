"""The NordSteel Parking Lot Murder  (truth: GUILTY)"""
from cases.model import CasePack

CASE = CasePack(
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
        "witnesses": "Twenty people have been summoned. Each side may call three, and nobody can be called twice. Not everyone will say what the side calling them hopes.",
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
        ],
        "witness_intel": [
            "Police logged a phone call between Dean and Erik S., his closest friend at work, shortly before 22:00.",
            "Marta K. kept every message her brother sent her that night.",
            "Paul H. shares a wall with Dean's flat and has complained about the noise from it before.",
            "Detective Celik wrote two pages about Dean's hands in his report.",
            "Ray T. has cooperated fully and says he has 'nothing to hide'.",
            "Nina S. sits two desks from Ray T. and has never liked him.",
            "Dr. Wirth was brought in by Dean's union rep after the guard's statement leaked.",
            "Ali R. is at The Anvil most Thursdays from eight onward.",
        ],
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
        ],
        "witness_intel": [
            "Ray T. had every reason to hate Marcus, but people say he never left his desk that evening.",
            "You called Erik S. that night. You'd rather nobody asked him why.",
            "Bettina F. cleans the locker room in the evenings.",
            "Mia T. still answers your texts. You sent her one around half past nine.",
            "Hannah Berg in HR has your whole file.",
            "Ivan D. made a late delivery to Warehouse B and was on the lot around nine.",
            "Jonas Ek knows every camera on the site, and every blind spot.",
            "Officer Laine came to your flat at 22:40. You had just showered.",
        ],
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

    # 20 witnesses shared by both sides. Every answer is fixed; "helps" is
    # server-only and never sent to clients. Nobody is all one side: 9 lean
    # prosecution, 8 lean defense, 3 are even. Traps whose description points
    # the other way: Marta K. (victim's sister), Erik S. (Dean's friend),
    # Ray T. (the alternate suspect), Paul H. (Dean's neighbor).
    witness_pool=[
        {
            "id": "W01", "name": "Gary M.",
            "description": "Night security guard. Was on his round when he heard voices near Warehouse B.",
            "questions": [
                {"id": "W01_Q1", "text": "Whose voice did you hear?",
                 "answer": "It sounded like Dean. I've worked next to him for two years. I said 'similar' because I'm careful, not because I doubt it.",
                 "helps": "PROSECUTOR"},
                {"id": "W01_Q2", "text": "How far away were you, and could you see anything?",
                 "answer": "About forty meters, in the dark, with the presses still running inside. I saw nothing. I only heard.",
                 "helps": "DEFENDANT"},
                {"id": "W01_Q3", "text": "What happened after the voices stopped?",
                 "answer": "Ten minutes later or so, a man in a grey work jacket walked fast toward the main gate. I didn't see his face.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W02", "name": "Tom R.",
            "description": "Coworker on the same shift. Knew all about the $1,400 loan.",
            "questions": [
                {"id": "W02_Q1", "text": "How did Dean feel about the debt?",
                 "answer": "Furious. That week he said Marcus was making a fool of him in front of the whole floor.",
                 "helps": "PROSECUTOR"},
                {"id": "W02_Q2", "text": "What did Dean say when you clocked out?",
                 "answer": "'I'm sorting this with Marcus tonight, one way or another.'",
                 "helps": "PROSECUTOR"},
                {"id": "W02_Q3", "text": "Does Dean usually pay back what he owes?",
                 "answer": "Slowly, but yes. He owed me 300 last year and paid back every cent.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W03", "name": "Lisa D.",
            "description": "Bartender at The Anvil. Served a Pilsner to someone around the right time.",
            "questions": [
                {"id": "W03_Q1", "text": "Did you serve Dean that night?",
                 "answer": "A man like him ordered a Pilsner sometime after nine. I think it was him.",
                 "helps": "DEFENDANT"},
                {"id": "W03_Q2", "text": "How sure are you about the time and the face?",
                 "answer": "Not very. We were packed and I never really looked up. Could have been quarter past, could have been twenty to ten.",
                 "helps": "PROSECUTOR"},
                {"id": "W03_Q3", "text": "What do you remember about the man?",
                 "answer": "Grey NordSteel jacket with the orange stripe. Paid cash, kept quiet, sat at the end of the bar.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W04", "name": "Nina S.",
            "description": "Coworker. Heard Marcus and supervisor Ray T. argue at 18:30 that evening.",
            "questions": [
                {"id": "W04_Q1", "text": "What did you hear in the break room?",
                 "answer": "A screaming match. Ray told Marcus he'd regret going to HR.",
                 "helps": "DEFENDANT"},
                {"id": "W04_Q2", "text": "What did Ray stand to lose?",
                 "answer": "His job. Faking overtime gets you fired here, and Marcus had the printouts.",
                 "helps": "DEFENDANT"},
                {"id": "W04_Q3", "text": "Where was Ray later that evening?",
                 "answer": "At his desk. I saw him there at nine and again when I left at quarter to ten.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W05", "name": "Paul H.",
            "description": "Dean's neighbor. Saw him come home that night.",
            "questions": [
                {"id": "W05_Q1", "text": "How did Dean seem when he got home?",
                 "answer": "Calm. Hands in his pockets, said hello. Not like a man who'd just been in a fight.",
                 "helps": "DEFENDANT"},
                {"id": "W05_Q2", "text": "What happened after he got home?",
                 "answer": "He came in just after ten, and his washing machine ran until past midnight. It's right through my wall.",
                 "helps": "PROSECUTOR"},
                {"id": "W05_Q3", "text": "Did you notice any injuries?",
                 "answer": "No blood, no limp, nothing I could see under the streetlight.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W06", "name": "Ray T.",
            "description": "Shift supervisor. Marcus had filed an HR complaint against him.",
            "questions": [
                {"id": "W06_Q1", "text": "Did you have problems with Marcus?",
                 "answer": "Yes. His complaint could have cost me my job, and we shouted at each other that evening. I'm not proud of it.",
                 "helps": "DEFENDANT"},
                {"id": "W06_Q2", "text": "Where were you between 21:05 and 21:50?",
                 "answer": "At my desk. The cameras show me there the whole time. I never left the building.",
                 "helps": "PROSECUTOR"},
                {"id": "W06_Q3", "text": "Did Dean say anything to you about Marcus that day?",
                 "answer": "He asked me to move him off Marcus's crew. He said if he had to look at him much longer he'd do something stupid.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W07", "name": "Dr. Ingrid Hale",
            "description": "Medical examiner. Performed the autopsy on Marcus K.",
            "questions": [
                {"id": "W07_Q1", "text": "When did Marcus die?",
                 "answer": "Between 21:20 and 21:35. If you pushed me, I'd say the first half of that.",
                 "helps": "PROSECUTOR"},
                {"id": "W07_Q2", "text": "How was he killed?",
                 "answer": "Repeated blows from something heavy and narrow, like a length of steel pipe.",
                 "helps": "NEUTRAL"},
                {"id": "W07_Q3", "text": "Does anything on the body point to who did it?",
                 "answer": "Nothing medical. No foreign DNA under his nails, nothing that names anyone.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W08", "name": "Det. Omar Celik",
            "description": "Lead detective. Searched the scene and spoke to Dean at 22:40.",
            "questions": [
                {"id": "W08_Q1", "text": "What did you notice about Dean at 22:40?",
                 "answer": "Fresh scrapes on the knuckles of his right hand. He said he caught them on a pallet.",
                 "helps": "PROSECUTOR"},
                {"id": "W08_Q2", "text": "Did you find the weapon?",
                 "answer": "No. We searched the lot, Warehouse B and every bin along Foundry Road. Nothing.",
                 "helps": "DEFENDANT"},
                {"id": "W08_Q3", "text": "Tell us about the ID badge.",
                 "answer": "It lay on top of a fresh oil spill, clean side up. The lot was swept at eight, so it wasn't there from a smoke break at 19:45.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W09", "name": "Sanne Voss",
            "description": "Forensic chemist. Analysed the rust and oil on Dean's jacket.",
            "questions": [
                {"id": "W09_Q1", "text": "Where does the residue on the jacket come from?",
                 "answer": "It matches the racks inside Warehouse B, down to the type of oil.",
                 "helps": "PROSECUTOR"},
                {"id": "W09_Q2", "text": "Could ordinary work explain it?",
                 "answer": "Some of it, yes. Forklift drivers brush past those racks every shift.",
                 "helps": "DEFENDANT"},
                {"id": "W09_Q3", "text": "How did Dean's jacket compare to his coworkers'?",
                 "answer": "We tested six other jackets from his crew. His had about ten times as much, all on the right sleeve.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W10", "name": "Marta K.",
            "description": "The victim's sister. Marcus tried to call her at 21:22.",
            "questions": [
                {"id": "W10_Q1", "text": "What was the last message Marcus sent you?",
                 "answer": "At 21:15: 'Talking to Dean by B. Wish me luck.' Then a missed call at 21:22.",
                 "helps": "PROSECUTOR"},
                {"id": "W10_Q2", "text": "Was Marcus afraid of anyone?",
                 "answer": "Ray. Marcus told me Ray said he'd 'make him disappear from this company'.",
                 "helps": "DEFENDANT"},
                {"id": "W10_Q3", "text": "How many people owed Marcus money?",
                 "answer": "Half the floor. Marcus lent to everyone and chased everyone. Dean wasn't special.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W11", "name": "Kevin L.",
            "description": "Driver who found the body at 21:47, on his second pass along Foundry Road.",
            "questions": [
                {"id": "W11_Q1", "text": "What did you see on your first pass?",
                 "answer": "Around 21:39, a man in a grey work jacket crossing the lot toward the main gate, walking fast.",
                 "helps": "PROSECUTOR"},
                {"id": "W11_Q2", "text": "Could you identify him?",
                 "answer": "No. Hood up, back to me, bad light. I couldn't pick him out of a lineup.",
                 "helps": "DEFENDANT"},
                {"id": "W11_Q3", "text": "Why were you on Foundry Road?",
                 "answer": "It's my shortcut to the depot. I drive it every Thursday around then.",
                 "helps": "NEUTRAL"},
            ],
        },
        {
            "id": "W12", "name": "Hannah Berg",
            "description": "NordSteel HR manager. Handled Marcus's complaint against Ray T.",
            "questions": [
                {"id": "W12_Q1", "text": "How serious was the complaint against Ray?",
                 "answer": "Very. If it held up, Ray would have been dismissed and possibly charged.",
                 "helps": "DEFENDANT"},
                {"id": "W12_Q2", "text": "Does Dean have any history of violence at work?",
                 "answer": "None. Three years, a clean file, not even a warning.",
                 "helps": "DEFENDANT"},
                {"id": "W12_Q3", "text": "Did Dean ever come to HR about Marcus?",
                 "answer": "Once. He asked if we could stop Marcus telling people about the loan. He was humiliated, close to tears.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W13", "name": "Jonas Ek",
            "description": "Maintains the security cameras on the NordSteel site.",
            "questions": [
                {"id": "W13_Q1", "text": "Is the main gate the only way out on foot?",
                 "answer": "No. There's a gap in the rail fence behind Warehouse B, and no camera covers it.",
                 "helps": "DEFENDANT"},
                {"id": "W13_Q2", "text": "Can the gate footage be trusted?",
                 "answer": "Completely. The timestamps sync to network time every hour.",
                 "helps": "PROSECUTOR"},
                {"id": "W13_Q3", "text": "Could someone walk to The Anvil, have a beer and be back in 23 minutes?",
                 "answer": "I walked it for the police: 11 minutes each way at a brisk pace. That leaves about one minute for the beer.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W14", "name": "Ali R.",
            "description": "Regular at The Anvil. Was at the bar that night.",
            "questions": [
                {"id": "W14_Q1", "text": "Did you see a NordSteel worker at the bar around 21:20?",
                 "answer": "Yes, a big guy in the grey jacket with the orange stripe, down at the end of the bar.",
                 "helps": "DEFENDANT"},
                {"id": "W14_Q2", "text": "Was it the defendant?",
                 "answer": "Could be. Same build. I'd say yes, but I'd had a few by then.",
                 "helps": "DEFENDANT"},
                {"id": "W14_Q3", "text": "How many NordSteel workers drink at The Anvil?",
                 "answer": "On a Thursday? A dozen. Half the evening shift comes in after clocking out.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W15", "name": "Erik S.",
            "description": "Forklift driver. Dean's closest friend at NordSteel.",
            "questions": [
                {"id": "W15_Q1", "text": "What did Dean tell you after the shift?",
                 "answer": "That he was going to 'finally get it out of Marcus'. I told him to leave it till Monday.",
                 "helps": "PROSECUTOR"},
                {"id": "W15_Q2", "text": "Did Dean contact you later that night?",
                 "answer": "He called at 21:52 and asked me to say I'd been with him at The Anvil. I said no.",
                 "helps": "PROSECUTOR"},
                {"id": "W15_Q3", "text": "Was Dean's badge clip broken?",
                 "answer": "For weeks. He lost that badge twice in October and found it on the floor both times.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W16", "name": "Bettina F.",
            "description": "Evening cleaner in the main building, including the locker room.",
            "questions": [
                {"id": "W16_Q1", "text": "Did you see Dean after 21:41?",
                 "answer": "At the lockers around quarter to ten, changing into a clean shirt. He stuffed the old one in his bag.",
                 "helps": "PROSECUTOR"},
                {"id": "W16_Q2", "text": "Did you see Ray T. that evening?",
                 "answer": "At his desk all evening. I emptied his bin at half nine and he didn't even look up.",
                 "helps": "PROSECUTOR"},
                {"id": "W16_Q3", "text": "Was anyone else around Warehouse B that evening?",
                 "answer": "A delivery van was idling by B at nine. I didn't know the driver.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W17", "name": "Ivan D.",
            "description": "Van driver who made a late delivery to Warehouse B.",
            "questions": [
                {"id": "W17_Q1", "text": "When did you leave Warehouse B?",
                 "answer": "About 21:10. The gate log will have my plate.",
                 "helps": "NEUTRAL"},
                {"id": "W17_Q2", "text": "Did you see Marcus?",
                 "answer": "He was by B on his phone, shouting 'You'll get yours, Ray.' Then he hung up and lit a cigarette.",
                 "helps": "DEFENDANT"},
                {"id": "W17_Q3", "text": "Did you see anyone else?",
                 "answer": "A man standing by the rail fence at the back. Too dark to see more than that.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W18", "name": "Dr. Lena Wirth",
            "description": "Acoustics expert. Studied what the guard could have heard from his position.",
            "questions": [
                {"id": "W18_Q1", "text": "Can you recognise a voice from forty meters in an industrial lot?",
                 "answer": "Not reliably. With presses running, even familiar voices are misidentified about one time in three.",
                 "helps": "DEFENDANT"},
                {"id": "W18_Q2", "text": "Which way was the sound carrying that night?",
                 "answer": "There was an east wind. Sound from Warehouse B would carry toward the guard better than usual.",
                 "helps": "PROSECUTOR"},
                {"id": "W18_Q3", "text": "Could the guard tell how many people were arguing?",
                 "answer": "At least two. Beyond that I'd be guessing.",
                 "helps": "NEUTRAL"},
            ],
        },
        {
            "id": "W19", "name": "Mia T.",
            "description": "Dean's ex-girlfriend. They're still in touch.",
            "questions": [
                {"id": "W19_Q1", "text": "How is Dean with money?",
                 "answer": "Terrible. He owes everyone and hates being reminded of it.",
                 "helps": "PROSECUTOR"},
                {"id": "W19_Q2", "text": "Has Dean ever been violent?",
                 "answer": "He punched a door once after losing at cards. Never a person, not in four years.",
                 "helps": "DEFENDANT"},
                {"id": "W19_Q3", "text": "Did Dean contact you that night?",
                 "answer": "He texted at 21:30: 'Can't talk, at the Anvil.' I didn't think anything of it.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W20", "name": "Officer Kim Laine",
            "description": "First officer at the scene, 22:03.",
            "questions": [
                {"id": "W20_Q1", "text": "What did the scene tell you?",
                 "answer": "A fight, not a robbery. His wallet and watch were still on him.",
                 "helps": "PROSECUTOR"},
                {"id": "W20_Q2", "text": "Was there anything you couldn't explain?",
                 "answer": "Fresh footprints by the rail fence behind Warehouse B. We never matched them to anyone.",
                 "helps": "DEFENDANT"},
                {"id": "W20_Q3", "text": "How did Dean look when you reached his flat at 22:40?",
                 "answer": "Hair still wet. He said he'd just showered, and his jacket was hanging on the balcony.",
                 "helps": "PROSECUTOR"},
            ],
        },
    ],

    # Top-down site plan. Units are arbitrary (480 x 260); the client scales it.
    # Only public facts go in names and notes: all three players see the map.
    map={
        "size": [480, 260],
        "lines": [
            # compound fence, open where the main gate is
            {"points": [[200, 92], [200, 10], [10, 10], [10, 190], [200, 190], [200, 122]], "style": "fence"},
            # parking stalls along the top and bottom of the lot
            *[{"points": [[x, 15], [x, 45]], "style": "thin"} for x in range(235, 380, 20)],
            *[{"points": [[x, 160], [x, 190]], "style": "thin"} for x in range(235, 380, 20)],
            {"text": "(not to scale)", "at": [200, 244]},
        ],
        "elements": [
            {"id": "foundry_road", "name": "Foundry Road", "type": "road", "rect": [0, 196, 480, 26],
             "note": "The passing driver who found the victim came along here."},
            {"id": "east_lot", "name": "East parking lot", "type": "parking", "rect": [215, 15, 165, 175],
             "note": "Staff parking, east of the main gate."},
            {"id": "main_hall", "name": "NordSteel factory", "label": "Factory", "type": "building",
             "rect": [25, 25, 150, 105], "note": "Both men clocked out here at 21:10."},
            {"id": "break_room", "name": "Break room", "type": "room", "rect": [35, 35, 50, 35]},
            {"id": "security_post", "name": "Security post", "label": "Guard", "type": "building",
             "rect": [144, 146, 42, 28], "note": "The guard on duty heard voices around 21:25."},
            {"id": "warehouse_b", "name": "Warehouse B", "type": "building", "rect": [392, 25, 78, 120],
             "note": "Rust and machine oil on the victim's arm match this building."},
            {"id": "the_anvil", "name": "The Anvil (bar)", "label": "The Anvil", "type": "building",
             "rect": [20, 230, 80, 26], "note": "Dean V. says he was here 21:20 - 21:35. No exterior CCTV."},
            {"id": "apartment", "name": "Dean V.'s apartment", "label": "Apartment", "type": "building",
             "rect": [370, 230, 100, 26], "note": "Police reached Dean V. here at 22:40."},
            {"id": "staff_exit", "name": "Staff exit", "type": "door", "rect": [171, 72, 8, 16]},
            {"id": "main_gate", "name": "Main gate", "type": "door", "rect": [196, 92, 8, 30],
             "note": "Filmed Dean V. leaving at 21:18 and coming back at 21:41."},
            {"id": "lot_exit", "name": "Lot exit", "type": "door", "rect": [290, 186, 40, 8],
             "note": "Where the lot meets Foundry Road."},
            {"id": "cctv", "name": "CCTV camera", "type": "marker", "at": [190, 84],
             "note": "Points at the main gate."},
            {"id": "victim", "name": "Victim found here", "type": "marker", "at": [384, 128],
             "note": "Marcus K., found at 21:47. Scuff marks on the asphalt."},
            {"id": "badge", "name": "ID badge", "type": "marker", "at": [372, 116],
             "note": "Dean V.'s employee badge, 2 m from the body."},
            {"id": "phone", "name": "Broken phone", "type": "marker", "at": [368, 140],
             "note": "Screen smashed, 4 m from the body."},
        ],
        "travel": [
            {"from": "break_room", "to": "staff_exit", "mode": "walk", "time": "40 s"},
            {"from": "staff_exit", "to": "main_gate", "mode": "walk", "time": "30 s"},
            {"from": "main_gate", "to": "security_post", "mode": "walk", "time": "15 s"},
            {"from": "main_gate", "to": "warehouse_b", "mode": "walk", "time": "1 min"},
            {"from": "main_gate", "to": "the_anvil", "mode": "walk", "time": "11 min"},
            {"from": "main_gate", "to": "the_anvil", "mode": "drive", "time": "3 min"},
            {"from": "warehouse_b", "to": "the_anvil", "mode": "walk", "time": "12 min"},
            {"from": "the_anvil", "to": "apartment", "mode": "walk", "time": "20 min"},
            {"from": "the_anvil", "to": "apartment", "mode": "drive", "time": "6 min"},
            {"from": "main_gate", "to": "apartment", "mode": "drive", "time": "8 min"},
        ],
    },
)
