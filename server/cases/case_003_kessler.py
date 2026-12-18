"""The Kessler Dinner Poisoning  (truth: GUILTY)"""
from cases.model import CasePack

CASE = CasePack(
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
        {"id": "E1_WINE_GLASS", "name": "Arthur's Wine Glass",
         "description": "The one glass nobody washed. Heavy digitalis residue at the bottom. Every other glass from dinner was cleared and scrubbed spotless. Helpful, or very unhelpful?",
         "image": "res://assets/evidence/kessler/wine_glass.png", "map_location": "arthur_seat",
         "roles": ["PROSECUTOR", "DEFENDANT"]},
        {"id": "E2_PILL_ORGANIZER", "name": "Mother's Pill Organizer",
         "description": "Daniel's mother's weekly pill box, parked by the kitchen kettle. Her prescription matches the poison. Anyone making tea - or pretending to - walked right past it.",
         "image": "res://assets/evidence/kessler/pill_organizer.png", "map_location": "kettle",
         "roles": ["PROSECUTOR", "DEFENDANT"]},
        {"id": "E3_POURING", "name": "The Pouring Ritual",
         "description": "Guests agree Daniel poured every glass himself at the sideboard and carried Arthur's over personally. Daniel calls this 'being a good host'.",
         "image": "res://assets/evidence/kessler/pouring.png", "map_location": "sideboard",
         "roles": ["PROSECUTOR"]},
        {"id": "E4_BUYOUT_CONTRACT", "name": "Buyout Contract",
         "description": "In three weeks Daniel was to be bought out of Vance & Kessler. Arthur's death voided the deal and handed Daniel the whole firm. And the office espresso machine.",
         "image": "res://assets/evidence/kessler/buyout_contract.png", "map_location": "",
         "roles": ["PROSECUTOR"]},
        {"id": "E5_HEART_PILLS", "name": "Arthur's Own Heart Pills",
         "description": "Arthur had a known heart condition and took his own medication every day. He died of a heart drug. The defense would like a word about that.",
         "image": "res://assets/evidence/kessler/heart_pills.png", "map_location": "dining_room",
         "roles": ["DEFENDANT"]},
        {"id": "E6_KITCHEN_DETOUR", "name": "Marion's Kitchen Detour",
         "description": "Marion Vance - Arthur's ex-wife, in the middle of a vicious divorce - was seen drifting toward the kitchen before dinner. Nobody saw what for.",
         "image": "res://assets/evidence/kessler/kitchen_detour.png", "map_location": "kitchen",
         "roles": ["DEFENDANT"]},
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

    # -------------------------
    # MAP (public facts only)
    # -------------------------
    map={
        "size": [460, 300],
        "lines": [
            {"text": "(not to scale)", "at": [60, 296]},
        ],
        "elements": [
            {"id": "street", "name": "Street", "type": "road", "rect": [0, 268, 460, 20]},
            # no label: the rooms inside name themselves
            {"id": "house", "name": "The Kessler residence", "label": "", "type": "building", "rect": [20, 20, 420, 240]},
            {"id": "dining_room", "name": "Dining room", "type": "room", "rect": [20, 20, 240, 150],
             "note": "Where the dinner was held. Dinner was served at 20:30."},
            {"id": "kitchen", "name": "Kitchen", "type": "room", "rect": [260, 20, 180, 150],
             "note": "The chef who catered the dinner worked here."},
            {"id": "living_room", "name": "Living room", "label": "Living", "type": "room", "rect": [20, 170, 160, 90]},
            {"id": "hall", "name": "Entrance hall", "label": "Hall", "type": "room", "rect": [180, 170, 260, 90]},
            {"id": "sideboard", "name": "Sideboard", "type": "furniture", "rect": [70, 26, 110, 12],
             "note": "Daniel poured the wine here himself at 20:15."},
            {"id": "table", "name": "Dining table", "label": "Table", "type": "furniture", "rect": [60, 70, 160, 50]},
            {"id": "counter", "name": "Kitchen counter", "label": "", "type": "furniture", "rect": [300, 26, 134, 12]},
            {"id": "dining_kitchen_door", "name": "Kitchen door (dining room)", "type": "door", "rect": [256, 80, 8, 24]},
            {"id": "kitchen_hall_door", "name": "Kitchen door (hall)", "type": "door", "rect": [380, 166, 24, 8]},
            {"id": "dining_hall_door", "name": "Dining room door", "type": "door", "rect": [200, 166, 24, 8]},
            {"id": "living_dining_door", "name": "Living room door (dining room)", "type": "door", "rect": [80, 166, 24, 8]},
            {"id": "living_hall_door", "name": "Living room door (hall)", "type": "door", "rect": [176, 215, 8, 24]},
            {"id": "front_door", "name": "Front door", "type": "door", "rect": [296, 256, 30, 8],
             "note": "Six guests arrived at 19:30. No forced entry."},
            {"id": "arthur_seat", "name": "Arthur's seat", "type": "marker", "at": [140, 62],
             "note": "His wine glass held heavy drug residue. He collapsed here at 21:50."},
            {"id": "across_seat", "name": "Seat across from Arthur", "label": "Across", "type": "marker", "at": [140, 128],
             "note": "A dinner guest sat here, facing the victim."},
            {"id": "kettle", "name": "Kettle", "type": "marker", "at": [420, 50],
             "note": "Daniel's mother's pill organizer sat beside it. Her prescription matched the poison."},
        ],
        "travel": [
            {"from": "sideboard", "to": "arthur_seat", "mode": "walk", "time": "5 s"},
            {"from": "kettle", "to": "sideboard", "mode": "walk", "time": "15 s"},
        ],
    },
)
