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
)
