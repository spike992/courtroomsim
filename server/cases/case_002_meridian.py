"""The Meridian Gallery Theft  (truth: NOT_GUILTY)"""
from cases.model import CasePack

CASE = CasePack(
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
            "No painting recovered from any staff member or vehicle that night.",
            "The new alarm system, installed February 26th, can be armed and disarmed at the rear keypad or through a staff phone portal."
        ],
        "witnesses": "Twenty people have been summoned. Each side may call three, and nobody can be called twice. Not everyone will say what the side calling them hopes.",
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
        ],
        "witness_intel": [
            "Felix N. installed the new alarm system and walked the staff through it that week. He remembers who asked questions.",
            "Jo P. has shared a desk with Elena for two years and hears everything she says about money.",
            "Mr. Ortiz lives across the landing from Elena and doesn't miss much.",
            "Mrs. Brandt has been telling everyone at the club about the figure she saw. Her story has grown softer with each telling.",
            "Victor Hale is eager to help the court. He knows the building better than anyone.",
            "The board's treasurer had questions about the re-insurance. Not every board member shared them.",
            "Dmitri K. has worked the front desk for nine years and is fond of the junior staff.",
            "An independent appraiser signed off on the new valuation.",
        ],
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
        ],
        "witness_intel": [
            "Helena S. sits on the gallery board and voted on the re-insurance. She didn't vote the way Victor wanted.",
            "The caterers used the loading dock all evening.",
            "You asked Felix N. about the phone portal that week. You were only curious.",
            "Your ex-partner still talks about you to anyone who'll listen. Not all of it is kind.",
            "Ken W. owns the building and has been chasing the gallery for months.",
            "Dr. Sato has treated your migraines for three years.",
            "The bartender handed you a glass of water just before you left.",
            "A security consultant has written about how easily cards like yours can be copied.",
        ],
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

    # -------------------------
    # WITNESS POOL
    # -------------------------
    # 20 witnesses shared by both sides. Every answer is fixed; "helps" is
    # server-only. Totals: 25 P / 28 D / 7 N answers; 8 lean P, 8 lean D, 4 even.
    # Traps: Dmitri (looks P, helps D), Brandt, Felix, Jo, Ortiz (look D, help P),
    # Helena (looks P, helps D).
    witness_pool=[
        {
            "id": "W01", "name": "Dmitri K.",
            "description": "Front-desk guard. Signed staff in and out the night of the gala.",
            "questions": [
                {"id": "W01_Q1", "text": "How did Elena seem when she left?",
                 "answer": "Grey in the face, squinting at the lights. I offered to call her a cab, but she'd already booked one on her phone.",
                 "helps": "DEFENDANT"},
                {"id": "W01_Q2", "text": "Could she have come back in after signing out?",
                 "answer": "Not past me. But I did step away to help the caterers with a trolley for a few minutes around then.",
                 "helps": "PROSECUTOR"},
                {"id": "W01_Q3", "text": "Who went down the staff corridor after she left?",
                 "answer": "Mr. Hale, around twenty to nine. Said he needed something from his office.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W02", "name": "Victor Hale",
            "description": "Curator of the Meridian Gallery. Hosted the gala.",
            "questions": [
                {"id": "W02_Q1", "text": "How well did Elena know the building?",
                 "answer": "Every inch. She hung half the current show. She knew where the loading door was and how the alarm worked.",
                 "helps": "PROSECUTOR"},
                {"id": "W02_Q2", "text": "Where were you between 20:40 and 21:16?",
                 "answer": "Mostly in my office answering donors. I stepped out to the dock once to check on the caterers.",
                 "helps": "DEFENDANT"},
                {"id": "W02_Q3", "text": "Had Elena given you any cause for concern?",
                 "answer": "She asked me twice what 'The Blue Hour' was insured for. At the time I put it down to curiosity.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W03", "name": "Samir A.",
            "description": "Taxi driver. Picked Elena up outside the gallery.",
            "questions": [
                {"id": "W03_Q1", "text": "What was she like during the ride?",
                 "answer": "Silent, eyes shut, holding her head. Asked me to turn the radio off. She never touched her phone.",
                 "helps": "DEFENDANT"},
                {"id": "W03_Q2", "text": "Where exactly did you drop her?",
                 "answer": "Two streets short of the address on the app. She said she needed air before going up.",
                 "helps": "PROSECUTOR"},
                {"id": "W03_Q3", "text": "Did she ask you to stop anywhere on the way?",
                 "answer": "No. Straight there, twenty-six minutes on the meter.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W04", "name": "Adele Brandt",
            "description": "Gala donor. Noticed a figure near the main-hall partition.",
            "questions": [
                {"id": "W04_Q1", "text": "Describe the figure you saw.",
                 "answer": "A dark coat, by the partition. Tall, I thought - but I was sitting down, and from a chair everyone looks tall.",
                 "helps": "PROSECUTOR"},
                {"id": "W04_Q2", "text": "Could it have been a woman?",
                 "answer": "I suppose it could. Someone in heels, perhaps. Really, I only saw the coat.",
                 "helps": "PROSECUTOR"},
                {"id": "W04_Q3", "text": "Where did the figure go?",
                 "answer": "Toward the door to the staff corridor. I didn't watch for long.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W05", "name": "Felix N.",
            "description": "Alarm technician. Installed the new system on February 26th.",
            "questions": [
                {"id": "W05_Q1", "text": "Who received the new alarm code?",
                 "answer": "One name on the list: Mr. Hale. He said he'd pass it on to whoever needed it.",
                 "helps": "DEFENDANT"},
                {"id": "W05_Q2", "text": "How does the phone portal work?",
                 "answer": "Once a phone is registered it only asks for the card credentials - no code. Elena registered hers the day I installed it.",
                 "helps": "PROSECUTOR"},
                {"id": "W05_Q3", "text": "Did any staff ask you unusual questions?",
                 "answer": "Elena did. She wanted to know if the portal worked when you weren't in the building. I told her yes.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W06", "name": "Ruth O.",
            "description": "Insurance adjuster handling the gallery's claim.",
            "questions": [
                {"id": "W06_Q1", "text": "Was the re-valuation unusual?",
                 "answer": "Not really. An independent appraiser backed the figure and the paperwork was clean.",
                 "helps": "PROSECUTOR"},
                {"id": "W06_Q2", "text": "Who requested the re-valuation?",
                 "answer": "The request came from Mr. Hale's email, marked urgent.",
                 "helps": "DEFENDANT"},
                {"id": "W06_Q3", "text": "How quickly did the gallery file its claim?",
                 "answer": "Within thirty-six hours. Fast, but not unheard of after a theft.",
                 "helps": "NEUTRAL"},
            ],
        },
        {
            "id": "W07", "name": "Lars B.",
            "description": "Independent art appraiser. Valued 'The Blue Hour' in January.",
            "questions": [
                {"id": "W07_Q1", "text": "Is $480,000 a fair value?",
                 "answer": "Fair, even modest. The artist's prices have tripled at auction in two years.",
                 "helps": "PROSECUTOR"},
                {"id": "W07_Q2", "text": "Who asked you to do the appraisal?",
                 "answer": "Mr. Hale. He supplied the auction records himself.",
                 "helps": "DEFENDANT"},
                {"id": "W07_Q3", "text": "Could whoever took it sell it?",
                 "answer": "Quietly, to the wrong buyer, yes. There's always someone. Thirty or forty thousand in cash.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W08", "name": "Ken W.",
            "description": "Owns the building the gallery rents.",
            "questions": [
                {"id": "W08_Q1", "text": "Is the gallery up to date on rent?",
                 "answer": "Four months behind. I sent a final notice in February.",
                 "helps": "DEFENDANT"},
                {"id": "W08_Q2", "text": "What did the curator tell you about paying?",
                 "answer": "That a 'large sum' was coming in the spring and I'd be paid in full.",
                 "helps": "DEFENDANT"},
                {"id": "W08_Q3", "text": "Have you dealt with Elena?",
                 "answer": "Once. She dropped off a late cheque and apologised for it. Polite. Seemed embarrassed.",
                 "helps": "NEUTRAL"},
            ],
        },
        {
            "id": "W09", "name": "Jo P.",
            "description": "Gallery assistant. Shares a desk with Elena.",
            "questions": [
                {"id": "W09_Q1", "text": "Did Elena talk about money problems?",
                 "answer": "All the time. Loan payments, overdraft fees. She said she was 'one bad month from losing the flat.'",
                 "helps": "PROSECUTOR"},
                {"id": "W09_Q2", "text": "Did she ever mention 'The Blue Hour'?",
                 "answer": "She asked me once if I knew what it was worth now. I didn't think anything of it then.",
                 "helps": "PROSECUTOR"},
                {"id": "W09_Q3", "text": "Did she keep her keycard on her?",
                 "answer": "Not always. She'd leave her lanyard on the desk when she went for coffee. Anyone could've picked it up.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W10", "name": "Dr. Sato",
            "description": "Elena's family doctor.",
            "questions": [
                {"id": "W10_Q1", "text": "Does Elena really get migraines?",
                 "answer": "Three years of documented migraines. Bright lights and noise set them off - a gala is about the worst place for her.",
                 "helps": "DEFENDANT"},
                {"id": "W10_Q2", "text": "Did you hear from her after that night?",
                 "answer": "She called first thing the next morning for a repeat prescription. She sounded wrecked.",
                 "helps": "DEFENDANT"},
                {"id": "W10_Q3", "text": "Could she have faked one?",
                 "answer": "Anyone can say they have a headache. I can tell you her history, not what she felt that evening.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W11", "name": "Mr. Ortiz",
            "description": "Elena's neighbor across the landing.",
            "questions": [
                {"id": "W11_Q1", "text": "Did you see Elena come home that night?",
                 "answer": "No. Her windows were dark until gone ten.",
                 "helps": "PROSECUTOR"},
                {"id": "W11_Q2", "text": "Did you hear anything?",
                 "answer": "Her door, maybe, a bit after nine. Could have been the flat below.",
                 "helps": "DEFENDANT"},
                {"id": "W11_Q3", "text": "How has she seemed lately?",
                 "answer": "Stressed. There were debt collectors' letters in the hall with her name on.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W12", "name": "Bea L.",
            "description": "Caterer. Worked the gala from the loading dock.",
            "questions": [
                {"id": "W12_Q1", "text": "Was the loading door locked during the gala?",
                 "answer": "Propped open with a crate most of the night for our deliveries. Anyone could have walked in.",
                 "helps": "DEFENDANT"},
                {"id": "W12_Q2", "text": "Did you see anyone at the dock after nine?",
                 "answer": "A man in a dark coat carrying a long flat case out to the alley, about five past nine. I took him for an art handler.",
                 "helps": "DEFENDANT"},
                {"id": "W12_Q3", "text": "Is the glove one of yours?",
                 "answer": "No, we wear blue latex. I've no idea whose it is.",
                 "helps": "NEUTRAL"},
            ],
        },
        {
            "id": "W13", "name": "Det. Ana Moretti",
            "description": "Lead detective on the theft.",
            "questions": [
                {"id": "W13_Q1", "text": "Where was Elena's phone at 20:41?",
                 "answer": "Still on a cell tower beside the gallery. The taxi had barely pulled away.",
                 "helps": "PROSECUTOR"},
                {"id": "W13_Q2", "text": "What did you find at her flat?",
                 "answer": "No painting, no card reader, nothing from the gallery.",
                 "helps": "DEFENDANT"},
                {"id": "W13_Q3", "text": "Was the phone portal used that night?",
                 "answer": "The provider logged a portal session at 20:41 tied to her registered phone. We're still confirming it.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W14", "name": "Dr. Priya N.",
            "description": "Forensic scientist. Examined the glove from the loading dock.",
            "questions": [
                {"id": "W14_Q1", "text": "Is there DNA on the glove?",
                 "answer": "A partial, mixed profile. Elena can't be excluded - though neither can a third of the staff.",
                 "helps": "PROSECUTOR"},
                {"id": "W14_Q2", "text": "What kind of glove is it?",
                 "answer": "A cheap men's winter glove, size M. On a small woman's hand it would hang loose.",
                 "helps": "DEFENDANT"},
                {"id": "W14_Q3", "text": "How long had it been lying there?",
                 "answer": "Clean and dry. It was dropped that evening, not before.",
                 "helps": "NEUTRAL"},
            ],
        },
        {
            "id": "W15", "name": "Mira J.",
            "description": "Security consultant who writes about keycard systems.",
            "questions": [
                {"id": "W15_Q1", "text": "How hard is it to clone a card like Elena's?",
                 "answer": "Three seconds with a thirty-dollar reader, through a pocket or off a desk.",
                 "helps": "DEFENDANT"},
                {"id": "W15_Q2", "text": "Can a portal session be faked?",
                 "answer": "The portal checks the card credentials. The phone it says it came from is reported by the app itself - easy to fake if you know how.",
                 "helps": "DEFENDANT"},
                {"id": "W15_Q3", "text": "Would a cloned card leave a trace?",
                 "answer": "No. And that cuts both ways: the log can't tell a clone from the real card, so it can't prove there was one either.",
                 "helps": "NEUTRAL"},
            ],
        },
        {
            "id": "W16", "name": "Greta L.",
            "description": "Officer at Elena's bank.",
            "questions": [
                {"id": "W16_Q1", "text": "How bad were Elena's finances?",
                 "answer": "Overdrawn, two missed loan payments, and a new loan application the week before the gala. Declined.",
                 "helps": "PROSECUTOR"},
                {"id": "W16_Q2", "text": "Have there been any large deposits since?",
                 "answer": "None. No new accounts, no cash in. Her balance is exactly as bad as it was.",
                 "helps": "DEFENDANT"},
                {"id": "W16_Q3", "text": "Why did she want the loan?",
                 "answer": "The form says debt consolidation. She asked how fast a large payment could clear.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W17", "name": "Helena S.",
            "description": "Member of the gallery's board.",
            "questions": [
                {"id": "W17_Q1", "text": "Who pushed for the re-insurance?",
                 "answer": "Victor, hard. He went around the treasurer to get it signed.",
                 "helps": "DEFENDANT"},
                {"id": "W17_Q2", "text": "What did the curator say about Elena before the gala?",
                 "answer": "That she'd been distracted and asking about the collection's value. He seemed genuinely worried.",
                 "helps": "PROSECUTOR"},
                {"id": "W17_Q3", "text": "How were the gallery's finances?",
                 "answer": "Worse than the donors knew. The board was discussing closing by the summer.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W18", "name": "Luca F.",
            "description": "Bartender at the gala.",
            "questions": [
                {"id": "W18_Q1", "text": "What did Elena drink that night?",
                 "answer": "Just water. She asked me to switch off the lamp by the bar - said the light was killing her.",
                 "helps": "DEFENDANT"},
                {"id": "W18_Q2", "text": "Who was missing at the 21:20 toast?",
                 "answer": "Mr. Hale came in late, flushed, straightening his jacket. The director had to start without him.",
                 "helps": "DEFENDANT"},
                {"id": "W18_Q3", "text": "Did Elena say anything about the painting?",
                 "answer": "She said it was 'wasted on this crowd'. A bit bitter, I thought.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W19", "name": "Noah V.",
            "description": "Elena's ex-partner. They split last autumn.",
            "questions": [
                {"id": "W19_Q1", "text": "Is Elena the type to steal?",
                 "answer": "No. She once drove back to a shop to pay for a pen she'd walked out with.",
                 "helps": "DEFENDANT"},
                {"id": "W19_Q2", "text": "How did the break-up leave her finances?",
                 "answer": "Badly. I left her with the lease and half the debt. She was desperate - I'll admit that.",
                 "helps": "PROSECUTOR"},
                {"id": "W19_Q3", "text": "Did she ever talk about getting back at the gallery?",
                 "answer": "She said Victor treated her like furniture. That's a complaint, not a plan.",
                 "helps": "NEUTRAL"},
            ],
        },
        {
            "id": "W20", "name": "Officer Daniel Roe",
            "description": "First police officer on the scene at 21:40.",
            "questions": [
                {"id": "W20_Q1", "text": "How was the rear loading door opened?",
                 "answer": "Unlocked from the inside. No marks. Whoever opened it had a key or was already in.",
                 "helps": "PROSECUTOR"},
                {"id": "W20_Q2", "text": "Was the 21:16 re-arm entered at the keypad or the portal?",
                 "answer": "The panel doesn't record that. We asked.",
                 "helps": "NEUTRAL"},
                {"id": "W20_Q3", "text": "Who did you find in the staff corridor?",
                 "answer": "Mr. Hale, coming out of his office. He'd already phoned the insurer.",
                 "helps": "DEFENDANT"},
            ],
        },
    ],

    # -------------------------
    # MAP (public facts only)
    # -------------------------
    map={
        "size": [480, 310],
        "lines": [
            {"text": "(not to scale)", "at": [180, 300]},
        ],
        "elements": [
            {"id": "gallery_street", "name": "Gallery Street", "type": "road", "rect": [0, 250, 480, 24],
             "note": "The front of the gallery. Taxis pick up here."},
            {"id": "alley", "name": "Service alley", "label": "Alley", "type": "road", "rect": [436, 0, 44, 250],
             "note": "Runs behind the gallery out to Gallery Street."},
            # no label: the rooms inside name themselves
            {"id": "gallery", "name": "Meridian Gallery", "label": "", "type": "building", "rect": [20, 20, 400, 220]},
            {"id": "main_hall", "name": "Main hall", "type": "room", "rect": [20, 20, 250, 160],
             "note": "Where the gala was held. About 60 people."},
            {"id": "cloakroom", "name": "Cloakroom", "type": "room", "rect": [20, 180, 130, 60]},
            {"id": "lobby", "name": "Lobby", "type": "room", "rect": [150, 180, 120, 60]},
            {"id": "corridor", "name": "Staff corridor", "label": "Staff", "type": "room", "rect": [270, 20, 30, 220],
             "note": "Staff only. Links the lobby, the main hall, the offices and the dock."},
            {"id": "loading_dock", "name": "Loading dock", "type": "room", "rect": [300, 20, 120, 90],
             "note": "A black glove (size M) was found here."},
            {"id": "curators_office", "name": "Curator's office", "label": "Curator", "type": "room",
             "rect": [300, 110, 70, 70]},
            {"id": "crate_store", "name": "Crate store", "label": "Crates", "type": "room", "rect": [370, 110, 50, 70]},
            {"id": "staff_room", "name": "Staff room and lockers", "label": "Staff room", "type": "room",
             "rect": [300, 180, 120, 60]},
            {"id": "partition", "name": "Main-hall partition", "type": "furniture", "rect": [150, 50, 8, 90],
             "note": "A donor saw a figure in a dark coat near here around 21:00."},
            {"id": "bar", "name": "Bar", "type": "furniture", "rect": [200, 145, 55, 18],
             "note": "The 21:20 toast was held here."},
            {"id": "front_desk", "name": "Front desk", "label": "Desk", "type": "furniture", "rect": [160, 187, 44, 12],
             "note": "Staff sign in and out here. Elena signed out at 20:35."},
            {"id": "front_door", "name": "Front entrance", "type": "door", "rect": [195, 236, 30, 8]},
            {"id": "hall_arch", "name": "Hall entrance", "type": "door", "rect": [195, 176, 30, 8]},
            {"id": "cloak_door", "name": "Cloakroom door", "type": "door", "rect": [146, 205, 8, 16]},
            {"id": "corridor_lobby_door", "name": "Staff door (lobby)", "type": "door", "rect": [266, 205, 8, 16]},
            {"id": "corridor_hall_door", "name": "Staff door (main hall)", "type": "door", "rect": [266, 60, 8, 16]},
            {"id": "dock_door", "name": "Dock door", "type": "door", "rect": [296, 55, 8, 16]},
            {"id": "office_door", "name": "Office door", "type": "door", "rect": [296, 137, 8, 16]},
            {"id": "staff_room_door", "name": "Staff room door", "type": "door", "rect": [296, 205, 8, 16]},
            {"id": "crate_door", "name": "Crate store door", "type": "door", "rect": [385, 106, 16, 8]},
            {"id": "rear_door", "name": "Rear loading door", "type": "door", "rect": [416, 40, 8, 40],
             "note": "Found unlocked at 21:40. No forced entry."},
            {"id": "frame", "name": "Empty frame", "type": "marker", "at": [30, 95],
             "note": "Where 'The Blue Hour' hung. Cleanly removed."},
            {"id": "keypad", "name": "Alarm keypad", "type": "marker", "at": [285, 168],
             "note": "Disarmed 20:41, re-armed 21:16 with Elena's credentials. The system can also be used from a staff phone portal."},
            {"id": "glove", "name": "Black glove", "type": "marker", "at": [406, 92],
             "note": "Size M, beside the rear loading door."},
            {"id": "taxi_pickup", "name": "Taxi pickup", "type": "marker", "at": [168, 262],
             "note": "Elena's taxi left from here at 20:38."},
            {"id": "elena_home", "name": "Elena R.'s neighborhood (off the map)", "label": "Elena's area",
             "type": "building", "rect": [350, 282, 120, 24],
             "note": "The taxi dropped her two streets from home at 21:04."},
        ],
        "travel": [
            {"from": "front_desk", "to": "taxi_pickup", "mode": "walk", "time": "30 s"},
            {"from": "front_desk", "to": "keypad", "mode": "walk", "time": "1 min"},
            {"from": "keypad", "to": "curators_office", "mode": "walk", "time": "10 s"},
            {"from": "keypad", "to": "loading_dock", "mode": "walk", "time": "20 s"},
            {"from": "frame", "to": "loading_dock", "mode": "walk", "time": "1 min"},
            {"from": "partition", "to": "curators_office", "mode": "walk", "time": "40 s"},
            {"from": "taxi_pickup", "to": "elena_home", "mode": "drive", "time": "26 min"},
        ],
    },
)
