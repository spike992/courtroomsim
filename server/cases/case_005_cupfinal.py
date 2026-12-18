"""The Cup Final Fix  (truth: GUILTY)"""
from cases.model import CasePack

CASE = CasePack(
    case_id="BRIBERY_005_CUPFINAL",
    title="The Cup Final Fix",
    truth="GUILTY",
    truth_explanation=(
        "Referee Mira Kovac took 40,000 euros from a betting syndicate to make sure the National Cup "
        "Final ended 1-0 to Harbor Rovers. The money was routed through her brother-in-law's account "
        "two days before the match and withdrawn in cash the day after; he handed most of it to her. "
        "She disallowed Northfield's equalizer, cut off her VAR official's review request, and gave a "
        "soft 88th-minute penalty. Her three calls with an unregistered syndicate number that week were "
        "the arrangement, not a journalist. No other official received any money."
    ),

    public_summary={
        "charge": "Accepting a bribe to fix the outcome of a sporting match (match fixing)",
        "location": "National Stadium - Cup Final, Harbor Rovers vs. Northfield United",
        "date": "Saturday, May 23rd",
        "time_window": "Match 18:00 - 19:55; suspicious bets placed May 20 - 23",
        "the_match": {
            "result": "Harbor Rovers 1 - 0 Northfield United",
            "key_moments": [
                "63' - Northfield equalizer disallowed by the referee for a foul; no VAR review.",
                "88' - Penalty to Rovers for light contact in the box; scored.",
            ],
        },
        "victim": {
            "name": "The Football Federation, Northfield United, and the betting public",
            "harm": "A cup final decided by two contested calls. Unusual bets on the exact score paid out about 610,000 euros.",
        },
        "defendant": {
            "name": "Mira Kovac",
            "age": 41,
            "occupation": "Professional referee, fifteen years at the top level",
            "record": "No prior disciplinary record",
        },
        "timeline": [
            "May 20 - Betting markets see a spike of bets on the exact score 1-0 Rovers, mostly from new accounts.",
            "May 21 - 40,000 euros is deposited into the account of Kovac's brother-in-law, Ivo Maras.",
            "May 21 - Hotel CCTV shows Kovac meeting an unidentified man in the lobby.",
            "May 21 - 22 - Three calls between Kovac's phone and an unregistered number.",
            "May 23, 63' - Kovac disallows Northfield's equalizer. The VAR official asks for a review; she declines.",
            "May 23, 88' - Kovac awards Rovers a penalty, which decides the match.",
            "May 24 - Ivo Maras withdraws 38,000 euros in cash.",
            "June 2 - The federation's integrity unit refers the case to prosecutors.",
        ],
        "investigation": [
            "The unregistered number was later linked to a betting syndicate operating abroad.",
            "No other match official received unusual payments.",
            "The content of the phone calls is unknown; only their timing and length were recorded.",
        ],
        "known_witnesses": [
            "The VAR official from the final.",
            "A betting integrity analyst.",
            "Kovac's brother-in-law.",
        ],
    },

    prosecutor_private={
        "narrative": (
            "The money, the calls, the lobby meeting and the two decisions on the pitch line up too well "
            "to be chance. A referee with fifteen years of experience doesn't refuse a VAR review on a "
            "cup-deciding goal unless she has a reason to."
        ),
        "key_attacks": [
            "She overruled her own VAR official on the biggest call of the match. Make her explain why.",
            "40,000 euros reached her brother-in-law two days before the final and came out as cash the day after.",
            "Three calls with a syndicate number in the week of the final - 2, 4 and 11 minutes long.",
            "The bets were on the exact score, 1-0 Rovers. You only bet on that with confidence if you know who decides it.",
            "The hotel lobby meeting happened on May 21 - the same day the money arrived.",
        ],
        "evidence_strategy": "Open with E3 (the VAR override) - it's what everyone watched. Then E2 (the money) and E4 (the calls). Use E6 (the lobby meeting) to tie them together. Save E7 for when she claims the money was a business payment.",
        "weaknesses_to_watch": [
            "Both calls are arguable on video. Don't claim they were obviously wrong.",
            "You only have the timing of the calls, not what was said.",
            "The man in the lobby has never been identified.",
            "She has a spotless fifteen-year record. Don't attack her career - attack this match.",
        ],
    },

    defendant_private={
        "narrative": (
            "You've refereed 400 matches without a mark against your name. Both calls were judgment "
            "calls you would make again. The money in Ivo's account has nothing to do with you. You're "
            "the easy target because you were the one holding the whistle."
        ),
        "the_calls": {
            "disallowed_goal": "From your angle there was a clear push on the defender before the shot. The rules let the referee decline a review when she is certain.",
            "penalty": "The defender clipped the striker's ankle. Light contact is still contact.",
        },
        "the_money": {
            "story": "Ivo says the 40,000 euros was a payment for used machinery from his side business.",
            "weakness": "He has no paperwork for the sale, his company has been dormant for two years, and he withdrew almost all of it in cash.",
        },
        "the_phone_calls": "You say an unknown number kept calling that week - a journalist chasing an interview - and you hung up. The calls lasted 2, 4 and 11 minutes.",
        "strategy_hints": [
            "Every top referee makes contested calls. Point out that about 1 in 12 VAR review requests are declined league-wide.",
            "Nobody knows what was said on those calls or who the man in the lobby was.",
            "The money went to Ivo, not to you. Make them prove it reached you.",
            "Your record is your best asset: fifteen years, 400 matches, no complaints.",
            "Don't attack the VAR official. Say you respected the protocol and called what you saw.",
        ],
    },

    evidence_cards=[
        {"id": "E1_VAR_LOG", "name": "VAR Log, 63rd Minute",
         "description": "The VAR official asked for a review of the disallowed equalizer. Kovac said no. That's allowed - referees decline about 1 in 12 review requests - but in a final?",
         "image": "res://assets/evidence/cupfinal/var_log.png", "map_location": "review_monitor",
         "roles": ["PROSECUTOR"]},
        {"id": "E2_BANK_STATEMENT", "name": "Brother-in-Law's Bank Statement",
         "description": "40,000 euros lands in Ivo Maras's account on May 21 from a company abroad. On May 24 he takes out 38,000 in cash. Ivo sells machinery. None in two years.",
         "image": "res://assets/evidence/cupfinal/bank_statement.png", "map_location": "",
         "roles": ["PROSECUTOR"]},
        {"id": "E3_HOTEL_CCTV", "name": "Hotel Lobby Footage",
         "description": "May 21: Kovac chats with an unidentified man in her hotel lobby for about six minutes. Nobody knows who he is. His hat is doing most of the talking.",
         "image": "res://assets/evidence/cupfinal/hotel_cctv.png", "map_location": "hotel",
         "roles": ["PROSECUTOR", "DEFENDANT"]},
        {"id": "E4_PHONE_BILL", "name": "Kovac's Phone Bill",
         "description": "Three calls with an unregistered number on May 21 and 22: 2, 4 and 11 minutes long. The number is linked to a betting syndicate. What was said is unknown.",
         "image": "res://assets/evidence/cupfinal/phone_bill.png", "map_location": "",
         "roles": ["PROSECUTOR", "DEFENDANT"]},
        {"id": "E5_CAREER_RECORD", "name": "Career Record",
         "description": "Fifteen years, 400 top-level matches, not one disciplinary issue. Rated a top-five referee three seasons running. Owns a lot of very shiny whistles.",
         "image": "res://assets/evidence/cupfinal/career_record.png", "map_location": "officials_room",
         "roles": ["DEFENDANT"]},
        {"id": "E6_REVIEW_PANEL", "name": "Retired Referees' Verdict",
         "description": "Three retired refs rewatched both calls. Two of three: the disallowed goal was 'defensible'. Two of three: the penalty was 'soft but within the rules'.",
         "image": "res://assets/evidence/cupfinal/review_panel.png", "map_location": "penalty",
         "roles": ["DEFENDANT"]},
    ],

    questions_pool=[
        "Why did you decline the VAR review on the disallowed goal?",
        "What was said in the three calls with that unregistered number?",
        "Who did you meet in the hotel lobby on May 21?",
        "Did you know about the 40,000 euros deposited into your brother-in-law's account?",
        "Why would Ivo withdraw almost all of it in cash the day after the final?",
        "In 400 matches, how often have you declined a VAR review on a goal?",
        "The bets were on the exact score you produced. How do you explain that?",
        "If both calls were correct, why do you think the integrity unit referred you?",
    ],

    witnesses={
        "PROSECUTOR": [
            {
                "id": "W_P1",
                "name": "Stefan Ruud - VAR Official",
                "description": "Was in the video room for the final and requested the review she declined.",
                "questions": [
                    {
                        "id": "W_P1_Q1",
                        "text": "What did you see on the disallowed goal?",
                        "pro": "A clean goal. Shoulder to shoulder, well within the rules. I asked for a review because it was obvious.",
                        "anti": "There was contact before the shot. I wanted a second look, but I wouldn't call it a clear error either way.",
                    },
                    {
                        "id": "W_P1_Q2",
                        "text": "How did she respond to your review request?",
                        "pro": "She cut me off - 'I've seen it, decision stands' - before I'd finished. No referee has ever done that to me on a goal in a final.",
                        "anti": "Calmly. She said she had a clear view and was confident. Referees are allowed to do that.",
                    },
                    {
                        "id": "W_P1_Q3",
                        "text": "Had you ever doubted her integrity before?",
                        "pro": "Not before. But looking back, the key calls in her last three big matches all went the way the odd bets did.",
                        "anti": "Never. Before this I'd have said she was the most honest referee I've worked with.",
                    },
                ],
            },
            {
                "id": "W_P2",
                "name": "Hana Brezic - Betting Integrity Analyst",
                "description": "Monitors betting markets for the federation; flagged the final.",
                "questions": [
                    {
                        "id": "W_P2_Q1",
                        "text": "What was unusual about the betting on the final?",
                        "pro": "Around 300 new accounts bet on 1-0 Rovers in three days - a market that's normally dead. That pattern only shows up when someone knows the result.",
                        "anti": "There was a spike, but final-week spikes happen. And 1-0 is the most common cup final score there is.",
                    },
                    {
                        "id": "W_P2_Q2",
                        "text": "Can you link the bets to the referee?",
                        "pro": "The accounts trace back to the same syndicate whose number is on her phone. That's the link.",
                        "anti": "Directly? No. I can link the bets to the syndicate, not to her.",
                    },
                    {
                        "id": "W_P2_Q3",
                        "text": "Have you seen this pattern before?",
                        "pro": "Yes - in two earlier fixing cases, both proven. It's a fingerprint.",
                        "anti": "Sometimes it's just a tip that goes viral on a forum. Not every spike is a fix.",
                    },
                ],
            },
            {
                "id": "W_P3",
                "name": "Ivo Maras - Brother-in-Law",
                "description": "The 40,000 euros went into his account. Testifying under subpoena.",
                "questions": [
                    {
                        "id": "W_P3_Q1",
                        "text": "Where did the 40,000 euros come from?",
                        "pro": "A man I'd never met. Mira gave him my account number - she said it was safer than using hers.",
                        "anti": "A business payment. I sell used machinery. It had nothing to do with Mira.",
                    },
                    {
                        "id": "W_P3_Q2",
                        "text": "What did you do with the cash you withdrew?",
                        "pro": "Gave most of it to Mira in an envelope at her flat. I kept two thousand for my trouble.",
                        "anti": "Paid suppliers. Cash is how that trade works. Mira never saw a cent.",
                    },
                    {
                        "id": "W_P3_Q3",
                        "text": "Did Mira talk to you about the final beforehand?",
                        "pro": "She said, 'After Saturday, we're even for the wedding money.' I didn't ask what she meant.",
                        "anti": "Only that she was nervous - it was her first cup final. Normal stuff.",
                    },
                ],
            },
        ],
        "DEFENDANT": [
            {
                "id": "W_D1",
                "name": "Gareth Owusu - Retired Referee",
                "description": "Sat on the independent panel that reviewed the match footage.",
                "questions": [
                    {
                        "id": "W_D1_Q1",
                        "text": "Was disallowing the goal a reasonable call?",
                        "pro": "Yes. From the referee's angle the push looks clear. Two of our three panelists called it defensible.",
                        "anti": "Personally I thought it was a goal. I was the one panelist who voted against her.",
                    },
                    {
                        "id": "W_D1_Q2",
                        "text": "Was the penalty a reasonable call?",
                        "pro": "Soft, but there was contact. I've seen that given a hundred times.",
                        "anti": "That's not a penalty in a final. You let that go nine times out of ten.",
                    },
                    {
                        "id": "W_D1_Q3",
                        "text": "Is declining a VAR review unusual?",
                        "pro": "No. About one in twelve requests are declined. Confident referees do it all the time.",
                        "anti": "On a goal in a cup final? That's rare. I never did it once in my career.",
                    },
                ],
            },
            {
                "id": "W_D2",
                "name": "Lukas Brenner - Referee Assessor",
                "description": "Has graded Kovac's matches for eight years.",
                "questions": [
                    {
                        "id": "W_D2_Q1",
                        "text": "How would you describe her refereeing over the years?",
                        "pro": "Consistently excellent. Top five three seasons running. Nothing in her history hints at anything like this.",
                        "anti": "Very good, though she's always been decisive to a fault. She hates being second-guessed.",
                    },
                    {
                        "id": "W_D2_Q2",
                        "text": "Did anything change in her recent matches?",
                        "pro": "Nothing. Her last ten assessments were all above average.",
                        "anti": "Her last few matches had more contested big calls than usual. I noted it at the time.",
                    },
                    {
                        "id": "W_D2_Q3",
                        "text": "Do referees get contacted by strangers?",
                        "pro": "Constantly - journalists, agents, cranks. Most of us get odd calls from unknown numbers. It means nothing on its own.",
                        "anti": "Sometimes, but we're told to report every approach. She never reported one.",
                    },
                ],
            },
            {
                "id": "W_D3",
                "name": "Petra Kovac - Defendant's Sister",
                "description": "Married to Ivo Maras; knows the family's finances.",
                "questions": [
                    {
                        "id": "W_D3_Q1",
                        "text": "Did Mira lend you and Ivo money for your wedding?",
                        "pro": "No - our parents paid for the wedding. There's no debt between Ivo and Mira.",
                        "anti": "Yes, she lent us about 30,000 two years ago. Ivo never paid it back.",
                    },
                    {
                        "id": "W_D3_Q2",
                        "text": "Where did the 40,000 euros come from?",
                        "pro": "Ivo's business. He sells used machinery and gets paid in lumps. It's how he's always worked.",
                        "anti": "I honestly don't know. Ivo's been secretive about money this year.",
                    },
                    {
                        "id": "W_D3_Q3",
                        "text": "How did Mira seem in the days before the final?",
                        "pro": "Nervous and excited - it was the biggest match of her life. Nothing more.",
                        "anti": "Jumpy. She kept checking her phone and stepping out of the room to take calls.",
                    },
                ],
            },
        ],
    },

    # -------------------------
    # MAP (public facts only)
    # -------------------------
    map={
        "size": [500, 340],
        "lines": [
            {"text": "(not to scale)", "at": [380, 336]},
            {"points": [[250, 70], [250, 250]], "style": "thin"},
            {"text": "Rovers' goal", "at": [108, 104]},
            {"text": "Northfield's goal", "at": [392, 104]},
        ],
        "elements": [
            # no label: the parts inside name themselves
            {"id": "stadium", "name": "National Stadium", "label": "", "type": "building", "rect": [20, 20, 460, 280]},
            {"id": "main_stand", "name": "Main stand", "type": "area", "rect": [80, 24, 340, 40]},
            {"id": "pitch", "name": "Pitch", "label": "", "type": "area", "rect": [80, 70, 340, 180],
             "note": "Cup Final, 18:00 - 19:55. Harbor Rovers 1 - 0 Northfield United."},
            {"id": "rovers_box", "name": "Penalty area - Rovers' goal (2nd half)", "label": "",
             "type": "area", "rect": [80, 115, 56, 90]},
            {"id": "northfield_box", "name": "Penalty area - Northfield's goal (2nd half)", "label": "",
             "type": "area", "rect": [364, 115, 56, 90]},
            {"id": "officials_room", "name": "Referees' room", "label": "Referees", "type": "room",
             "rect": [30, 260, 110, 36]},
            {"id": "var_room", "name": "Video room (VAR)", "label": "VAR room", "type": "room",
             "rect": [360, 260, 110, 36],
             "note": "The VAR official watched the final from here."},
            {"id": "disallowed_goal", "name": "63' - Northfield equalizer", "label": "63'", "type": "marker",
             "at": [100, 150],
             "note": "Disallowed by the referee for a foul. The VAR official asked for a review; Kovac declined."},
            {"id": "penalty", "name": "88' - Penalty to Rovers", "label": "88'", "type": "marker", "at": [384, 160],
             "note": "Given for light contact in the box. Scored - the only goal of the match."},
            {"id": "review_monitor", "name": "Pitchside review monitor", "label": "Monitor", "type": "marker",
             "at": [250, 258],
             "note": "No review at 63'."},
            {"id": "hotel", "name": "Kovac's hotel (off the map)", "label": "Hotel", "type": "building",
             "rect": [20, 308, 150, 24],
             "note": "May 21: lobby CCTV shows Kovac meeting an unidentified man."},
        ],
    },
)
