"""The Halvard Square Riot  (truth: NOT_GUILTY)"""
from cases.model import CasePack

CASE = CasePack(
    case_id="INCITE_004_HALVARD",
    title="The Halvard Square Riot",
    truth="NOT_GUILTY",
    truth_explanation=(
        "Tomas Reyner gave a fiery but lawful speech. The breach of the Council Hall was planned "
        "three days earlier by a small group calling itself the Ironside Crew, who coordinated in a "
        "private chat, brought pry bars, and forced the east service door at 14:52 - while Reyner was "
        "still speaking at the far end of the square. 'Fight like hell for these jobs' was rally "
        "rhetoric he had used for years, he told the crowd to march peacefully, and the permitted "
        "march route ended at the Hall steps. Incitement requires words aimed at, and likely to "
        "produce, immediate lawless action. His were not, and the people who broke in did not wait "
        "for him."
    ),

    public_summary={
        "charge": "Incitement to riot following the storming of the Harrow City Council Hall",
        "location": "Halvard Square and the Harrow City Council Hall, Harrow City",
        "date": "Monday, March 9th",
        "time_window": "Rally 13:30 - 15:10; Hall breached at 14:52",
        "event": {
            "background": "The City Council was holding its final vote on the Dockland Closure Bill, which would shut the Halvard shipyard and end about 3,000 jobs.",
            "crowd": "Roughly 4,000 people at a permitted rally in Halvard Square, 300 meters from the Council Hall.",
        },
        "victim": {
            "name": "Harrow City Council and the Hall staff",
            "harm": "Council chamber breached, vote suspended for six hours, 11 people injured including 4 security officers, about $380,000 in damage.",
        },
        "defendant": {
            "name": "Tomas Reyner",
            "age": 52,
            "occupation": "Union organizer, Halvard Workers' Alliance",
            "role_at_rally": "Main speaker",
        },
        "timeline": [
            "13:30 - Rally opens in Halvard Square under a city permit. The march route ends at the Hall steps.",
            "14:20 - Reyner begins his speech. Inside the Hall, the council opens the vote at 14:30.",
            "14:41 - Reyner: 'March to that Hall and make them hear you. Fight like hell for these jobs.'",
            "14:44 - Reyner: 'We march peacefully, we march proudly, and we let them see how many we are.'",
            "14:52 - A group forces the Hall's east service door with pry bars.",
            "15:00 - Reyner finishes and leads the main march toward the Hall.",
            "15:06 - Crowd surge at the front steps; some marchers follow others into the building.",
            "15:31 - Reyner posts: 'Whoever is inside the Hall - get out now. This is not us.'",
            "21:15 - The council resumes and passes the bill.",
        ],
        "scene": [
            "East service door pried open; pry bars and bolt cutters left behind.",
            "Council chamber doors damaged; papers and furniture thrown.",
            "Banners in the chamber read 'TAKE IT BACK' - the slogan from Reyner's campaign posters.",
            "No witness or camera places Reyner inside the building.",
        ],
        "witnesses": "Twenty people have been summoned. Each side may call three, and nobody can be called twice. Not everyone will say what the side calling them hopes.",
    },

    prosecutor_private={
        "narrative": (
            "Reyner whipped up a furious crowd, pointed them at the Hall at the exact moment of the vote, "
            "and told them to fight. 'Take it back' was his slogan, and it was hung inside the chamber. "
            "Words have consequences. He lit the match and then claimed he never meant it to burn."
        ),
        "key_attacks": [
            "'Fight like hell' and 'make them hear you', said to an angry crowd 300 meters from the vote. Ask what else he expected them to do.",
            "He chose the timing: the speech peaked just as the vote began, and the march ended at the Hall doors.",
            "His slogan 'Take it back' was hung inside the chamber. The rioters were acting in his name.",
            "He waited 39 minutes after the breach to tell anyone to leave. A leader who didn't want this would have stopped it at once.",
            "The cooperating rioter, Dale Brandt, says the crowd took the speech as the signal to go in.",
        ],
        "evidence_strategy": "Lead with E1 (the speech) and E2 (the timing). Use E5 (the 'Take it back' banners) for impact. Hold E6 (the delayed post) to answer 'he called for calm'.",
        "weaknesses_to_watch": [
            "The door was forced at 14:52, while he was still speaking. Don't claim the crowd stormed in after he finished.",
            "Dale Brandt has a plea deal. Expect his credibility to be attacked.",
            "The march had a permit ending at the Hall steps. Don't call the march itself illegal.",
            "He did say 'peacefully'. Don't pretend he didn't - argue it was drowned out.",
        ],
        "witness_intel": [
            "Councillor Holm was in the chamber when the doors gave way and has spoken to the press every day since.",
            "Leo Hartmann was hired by the city after the riot to go through everything posted online.",
            "Mikael Dorn lost the union presidency to Reyner in 2019 and has never hidden what he thinks of him.",
            "Bjorn Ekdahl has been Reyner's friend for thirty years and drove him to the rally.",
            "Officer Ruud was hurt at the east door and is still on sick leave. He has asked to testify.",
            "Detective Moe seized Reyner's phone. Her report is 200 pages and the defense has requested all of it.",
            "Sofia Brenn kept every draft of the speech, including the one Reyner marked up on the morning of the rally.",
            "Ivo Starck refused every deal offered to him. He calls this trial 'a stitch-up'.",
        ],
    },

    defendant_private={
        "narrative": (
            "You gave the speech you've given for twenty years. Fighting for jobs means organizing, "
            "striking and voting - not breaking doors. You never told anyone to go inside. The people "
            "who broke in planned it days earlier, brought tools, and started while you were still on "
            "stage. You're being blamed because you're the face of the movement."
        ),
        "the_speech": {
            "key_line": "'Fight like hell for these jobs' - a phrase you have used at every rally since 2009. It's printed on the union t-shirts.",
            "you_also_said": "'We march peacefully, we march proudly, and we let them see how many we are.' (14:44)",
            "meaning": "'Make them hear you' meant being loud on the steps, where the permit ended.",
        },
        "the_real_planners": {
            "who": "The Ironside Crew - about 20 people with no connection to your union.",
            "evidence": "Investigators recovered their private chat: three days before the rally they planned to 'go in through the east door'.",
            "weakness": "You can't prove none of them were influenced by your speech.",
        },
        "the_delay": "You were leading the march, then talking to police at the steps. You only learned people were inside at 15:25, and posted at 15:31.",
        "strategy_hints": [
            "Incitement means urging people to commit a crime right now, in a way that makes it likely. 'Fight for jobs' is not an instruction to break a door.",
            "Timeline: the door was forced at 14:52. You finished at 15:00. They didn't wait for any signal from you.",
            "The Ironside chat is your strongest card - the plan existed before you said a word.",
            "Dale Brandt gets two years off his sentence for blaming you. Make the judge ask why.",
            "Never defend the riot. Condemn it, and make clear it wasn't yours.",
        ],
        "witness_intel": [
            "Ruth Okafor has stood beside you at every rally since 2009.",
            "Jonas Pike's livestream is public and timestamped to the second.",
            "You vented to Bjorn Ekdahl the whole drive in. You don't remember everything you said.",
            "Sgt. Mendez's radio log has a gap between 15:00 and 15:20, and you were carrying that radio.",
            "Petra Lund was in the front row. She's angry at the council, and not always calm herself.",
            "The mayor's office was briefed by police about 'outside agitators' two days before the rally.",
            "Nils Berg's channel has called you 'the man who burned Harrow' every day since the riot.",
            "Arne Tollefsen handled your permit, and the extra request you made the week before.",
        ],
    },

    evidence_cards=[
        {"id": "E1_SPEECH_TRANSCRIPT", "name": "Speech Transcript",
         "description": "14:41: 'March to that Hall and make them hear you. Fight like hell for these jobs.' 14:44: 'We march peacefully, we march proudly.' Pick your favorite line.",
         "image": "res://assets/evidence/halvard/speech_transcript.png", "map_location": "stage",
         "roles": ["PROSECUTOR", "DEFENDANT"]},
        {"id": "E2_TAKE_IT_BACK", "name": "'TAKE IT BACK' Banner",
         "description": "Left behind in the council chamber, carrying Reyner's own campaign slogan. The union printed that slogan on thousands of posters. Also on a few mugs.",
         "image": "res://assets/evidence/halvard/take_it_back.png", "map_location": "chamber",
         "roles": ["PROSECUTOR"]},
        {"id": "E3_DOOR_LOG", "name": "East Door Security Log",
         "description": "The east service door was forced with pry bars at 14:52. The livestream shows Reyner mid-sentence on stage, 300 meters away, at that exact second.",
         "image": "res://assets/evidence/halvard/door_log.png", "map_location": "east_door",
         "roles": ["DEFENDANT"]},
        {"id": "E4_PRY_BARS", "name": "Abandoned Pry Bars",
         "description": "Pry bars and bolt cutters, left at the east door. Somebody came to the rally very well prepared. The question is who got them that excited.",
         "image": "res://assets/evidence/halvard/pry_bars.png", "map_location": "east_door",
         "roles": ["PROSECUTOR", "DEFENDANT"]},
        {"id": "E5_LATE_POST", "name": "The 15:31 Post",
         "description": "'Whoever is inside the Hall - get out now. This is not us.' Posted 39 minutes after the door was forced. Fast for a union. Slow for a fire alarm.",
         "image": "res://assets/evidence/halvard/late_post.png", "map_location": "",
         "roles": ["PROSECUTOR"]},
        {"id": "E6_MARCH_PERMIT", "name": "City March Permit",
         "description": "Stamped, signed and laminated: a permitted march ending at the Hall's front steps, with union marshals in yellow vests. The steps, not the chamber.",
         "image": "res://assets/evidence/halvard/march_permit.png", "map_location": "front_steps",
         "roles": ["DEFENDANT"]},
    ],

    questions_pool=[
        "When you said 'fight like hell', what exactly did you want the crowd to do?",
        "Why did your march end at the doors of the Hall during the vote?",
        "The east door was forced at 14:52. Where were you, and what were you saying?",
        "Your slogan 'Take it back' was hung inside the chamber. How do you explain that?",
        "Why did it take you 39 minutes to tell people to leave the building?",
        "Did you have any contact with the Ironside group before the rally?",
        "You said 'peacefully' once. Did you think one word would hold back 4,000 angry people?",
        "Dale Brandt says your speech was the signal. Why would he say that if it weren't true?",
    ],

    # 20 witnesses shared by both sides. Every answer is fixed; "helps" is
    # server-only and never sent to clients. 3 witnesses help only the
    # prosecution, 4 only the defense, 13 are split; several are traps whose
    # description points the other way (Ekdahl, Ruud, Brenn, Mendez).
    witness_pool=[
        {
            "id": "W01", "name": "Officer Lena Fischer",
            "description": "Council Hall security, posted at the front steps all afternoon.",
            "questions": [
                {"id": "W01_Q1", "text": "How did the crowd behave when the march reached the Hall?",
                 "answer": "Furious. They were chanting 'fight like hell' as they hit the steps. It went from protest to mob in about a minute.",
                 "helps": "PROSECUTOR"},
                {"id": "W01_Q2", "text": "Did you see the defendant go near the doors?",
                 "answer": "No. He stayed at the bottom of the steps talking to my sergeant. He never came up.",
                 "helps": "DEFENDANT"},
                {"id": "W01_Q3", "text": "Were you hurt that day?",
                 "answer": "A bottle hit me on the steps around 15:10. Eight stitches. Whoever threw it was wearing a union shirt.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W02", "name": "Dale Brandt",
            "description": "Rioter who entered the chamber. Pleaded guilty and is cooperating.",
            "questions": [
                {"id": "W02_Q1", "text": "Why did you go into the Hall?",
                 "answer": "Because Reyner told us to fight like hell and march on the Hall. We thought we had his blessing.",
                 "helps": "PROSECUTOR"},
                {"id": "W02_Q2", "text": "Did anyone plan the break-in before the rally?",
                 "answer": "There was a group chat. They talked about the east door days before. I only got added the night before.",
                 "helps": "DEFENDANT"},
                {"id": "W02_Q3", "text": "Did the defendant ever look at your group during the speech?",
                 "answer": "He pointed straight at us when he said 'make them hear you'. Everyone around me took that as the go.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W03", "name": "Prof. Ana Lindqvist",
            "description": "Crowd behavior researcher. Reviewed all the rally footage for the city.",
            "questions": [
                {"id": "W03_Q1", "text": "Can a speech like this cause a riot?",
                 "answer": "Yes. An angry crowd, a target, a deadline and the word 'fight'. The speaker sets the temperature.",
                 "helps": "PROSECUTOR"},
                {"id": "W03_Q2", "text": "What does the footage show after 14:41?",
                 "answer": "Chanting volume doubles and the crowd starts drifting toward the Hall within four minutes of 'fight like hell'.",
                 "helps": "PROSECUTOR"},
                {"id": "W03_Q3", "text": "Did saying 'peacefully' matter?",
                 "answer": "One word, said once, in a forty-minute speech. Crowds remember the loud lines, not the careful ones.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W04", "name": "Jonas Pike",
            "description": "Journalist. Livestreamed the whole speech from beside the stage.",
            "questions": [
                {"id": "W04_Q1", "text": "What did the defendant tell the crowd to do?",
                 "answer": "March to the steps, be loud, be seen, and do it peacefully. My recording never has him mention going inside.",
                 "helps": "DEFENDANT"},
                {"id": "W04_Q2", "text": "Where was the defendant at 14:52?",
                 "answer": "On stage, mid-sentence, 300 meters from the Hall. My stream is timestamped to the second.",
                 "helps": "DEFENDANT"},
                {"id": "W04_Q3", "text": "How did he react when he heard about the breach?",
                 "answer": "He went pale, grabbed a megaphone and started shouting for people to come out.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W05", "name": "Ruth Okafor",
            "description": "Union organizer. Has run rallies alongside the defendant for fifteen years.",
            "questions": [
                {"id": "W05_Q1", "text": "Has the defendant used this language before?",
                 "answer": "'Fight like hell for these jobs' is printed on our t-shirts. He's said it at every rally since 2009 and nothing like this ever happened.",
                 "helps": "DEFENDANT"},
                {"id": "W05_Q2", "text": "What did the union do to keep the march safe?",
                 "answer": "Forty marshals in yellow vests with orders to keep everyone outside the Hall. We drilled it the night before.",
                 "helps": "DEFENDANT"},
                {"id": "W05_Q3", "text": "Who are the Ironside Crew?",
                 "answer": "Outsiders. They turned up at two of our meetings to recruit and Tomas threw them out himself.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W06", "name": "Sgt. Paul Mendez",
            "description": "Police liaison who planned the march route with the defendant.",
            "questions": [
                {"id": "W06_Q1", "text": "How did the defendant work with police beforehand?",
                 "answer": "Properly. He planned the route with us, agreed the marshals, and gave us his radio channel.",
                 "helps": "DEFENDANT"},
                {"id": "W06_Q2", "text": "Could you reach him once the breach started?",
                 "answer": "I called him on that radio at 15:05 and again at 15:12. No answer either time.",
                 "helps": "PROSECUTOR"},
                {"id": "W06_Q3", "text": "Did he ever ask about getting inside the building?",
                 "answer": "Once, the week before. He asked if a delegation could carry a petition into the chamber during the vote. We said no.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W07", "name": "Councillor Margit Holm",
            "description": "Voted for the Closure Bill. Was in the chamber when it was breached.",
            "questions": [
                {"id": "W07_Q1", "text": "What did the people who broke in shout?",
                 "answer": "'Take it back!' Over and over. His slogan. Some of them were shouting his name.",
                 "helps": "PROSECUTOR"},
                {"id": "W07_Q2", "text": "Has the defendant targeted you before?",
                 "answer": "A week before the vote he named me at a rally and called me a traitor to the docks. I got threats the next day.",
                 "helps": "PROSECUTOR"},
                {"id": "W07_Q3", "text": "How did you feel during the breach?",
                 "answer": "I hid under my desk and texted my children goodbye. I am not exaggerating.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W08", "name": "Ivo Starck",
            "description": "Ironside Crew member. Charged with the break-in and refused every deal.",
            "questions": [
                {"id": "W08_Q1", "text": "When did your group decide to go into the Hall?",
                 "answer": "Friday, three days before. We had the door, the tools and the time worked out. We didn't need anybody's speech.",
                 "helps": "DEFENDANT"},
                {"id": "W08_Q2", "text": "What do you think of the defendant?",
                 "answer": "Reyner? He's a coward. Threw us out of the union hall in January for saying the council needed more than chanting.",
                 "helps": "DEFENDANT"},
                {"id": "W08_Q3", "text": "Why the east door?",
                 "answer": "A guy who used to work there told us it was the weakest door and the guard took his break at quarter to three.",
                 "helps": "NEUTRAL"},
            ],
        },
        {
            "id": "W09", "name": "Hanna Vik",
            "description": "Cleaner at the Council Hall, working the afternoon shift near the service corridors.",
            "questions": [
                {"id": "W09_Q1", "text": "What did you see at the east door?",
                 "answer": "About twenty men in black with crowbars at ten to three. The square was still full; you could hear the speech from inside.",
                 "helps": "DEFENDANT"},
                {"id": "W09_Q2", "text": "Were they wearing anything from the union?",
                 "answer": "No yellow vests, no union shirts. Balaclavas and work gloves.",
                 "helps": "DEFENDANT"},
                {"id": "W09_Q3", "text": "Did they say anything?",
                 "answer": "One of them laughed and yelled 'Reyner sends his regards!' as they went past me.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W10", "name": "Dr. Felix Amari",
            "description": "Emergency doctor at Harrow General. Treated people hurt in the riot.",
            "questions": [
                {"id": "W10_Q1", "text": "How serious were the injuries?",
                 "answer": "Two officers with fractures, one man with a head wound from a door frame. People could have died.",
                 "helps": "PROSECUTOR"},
                {"id": "W10_Q2", "text": "Where did your patients say they were hurt?",
                 "answer": "Most of them on the front steps after three o'clock, in the crush when the march arrived.",
                 "helps": "PROSECUTOR"},
                {"id": "W10_Q3", "text": "Did any patient talk about how it started?",
                 "answer": "One of the men in black bragged to the nurse that they'd 'planned it for a week' and 'the union lot were just cover'.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W11", "name": "Petra Lund",
            "description": "Shipyard welder. Stood in the front row of the rally.",
            "questions": [
                {"id": "W11_Q1", "text": "How did the crowd react to 'fight like hell'?",
                 "answer": "It roared. People started pushing toward the Hall straight away. I felt it in my chest.",
                 "helps": "PROSECUTOR"},
                {"id": "W11_Q2", "text": "Did anyone you marched with go inside?",
                 "answer": "No. The marshals kept us on the route and we stopped at the steps like we'd been told to.",
                 "helps": "DEFENDANT"},
                {"id": "W11_Q3", "text": "Did you hear him say 'peacefully'?",
                 "answer": "I did. A few people near me booed it. They wanted more than that.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W12", "name": "Mikael Dorn",
            "description": "Former union president. Lost the leadership election to the defendant in 2019.",
            "questions": [
                {"id": "W12_Q1", "text": "What kind of leader is the defendant?",
                 "answer": "A showman who plays with fire. He likes crowds angry because angry crowds vote for him.",
                 "helps": "PROSECUTOR"},
                {"id": "W12_Q2", "text": "Did he say anything to you before the rally?",
                 "answer": "At the shipyard gates that morning he told me, 'If they vote yes today, they'll regret it.'",
                 "helps": "PROSECUTOR"},
                {"id": "W12_Q3", "text": "Has a rally of his ever turned violent before?",
                 "answer": "...No. Never, in ten years. I'll give him that.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W13", "name": "Sofia Brenn",
            "description": "The defendant's speechwriter. Kept every draft of the speech.",
            "questions": [
                {"id": "W13_Q1", "text": "Where did 'fight like hell' come from?",
                 "answer": "It's been in every speech I've written for him since 2014. It's a union phrase, not a plan.",
                 "helps": "DEFENDANT"},
                {"id": "W13_Q2", "text": "Was the speech changed before the rally?",
                 "answer": "That morning Tomas crossed out 'rally in the square' and wrote in 'march to that Hall' himself.",
                 "helps": "PROSECUTOR"},
                {"id": "W13_Q3", "text": "Whose idea was the line about marching peacefully?",
                 "answer": "His. He made me move it earlier in the speech so it couldn't be missed.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W14", "name": "Arne Tollefsen",
            "description": "City permits officer. Handled the rally and march permit.",
            "questions": [
                {"id": "W14_Q1", "text": "Where did the march permit end?",
                 "answer": "At the front steps of the Hall. Not one meter further. The union agreed to that in writing.",
                 "helps": "DEFENDANT"},
                {"id": "W14_Q2", "text": "Did the union ask for extra safety measures?",
                 "answer": "They asked for crowd barriers on the steps. We didn't have enough to give them.",
                 "helps": "DEFENDANT"},
                {"id": "W14_Q3", "text": "Did the union make any other requests?",
                 "answer": "They asked for 200 seats in the public gallery during the vote. Denied - the gallery holds forty.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W15", "name": "Det. Karin Moe",
            "description": "Lead investigator. Seized phones from the defendant and the rioters.",
            "questions": [
                {"id": "W15_Q1", "text": "What did you find on the rioters' phones?",
                 "answer": "The Ironside chat. Plans for the east door dated March 6th. Pry bars, timings, who brings what.",
                 "helps": "DEFENDANT"},
                {"id": "W15_Q2", "text": "What did you find on the defendant's phone?",
                 "answer": "A text to his brother at 13:10: 'Today we take it back. All of it.'",
                 "helps": "PROSECUTOR"},
                {"id": "W15_Q3", "text": "Was the defendant in contact with the Ironside group?",
                 "answer": "Not once. No calls, no messages, no shared contacts. We looked hard.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W16", "name": "Leo Hartmann",
            "description": "Social media analyst hired by the city to study online activity around the rally.",
            "questions": [
                {"id": "W16_Q1", "text": "What was trending during the breach?",
                 "answer": "#FightLikeHell. Rioters inside the chamber posted it with selfies.",
                 "helps": "PROSECUTOR"},
                {"id": "W16_Q2", "text": "How did the defendant promote the rally?",
                 "answer": "A video the night before: 'Be there at the Hall. Make them hear you.' Half a million views.",
                 "helps": "PROSECUTOR"},
                {"id": "W16_Q3", "text": "Did the Ironside members follow the defendant online?",
                 "answer": "All nineteen of them followed his account and shared his rally posts.",
                 "helps": "PROSECUTOR"},
            ],
        },
        {
            "id": "W17", "name": "Bjorn Ekdahl",
            "description": "Shipyard foreman and the defendant's friend of thirty years.",
            "questions": [
                {"id": "W17_Q1", "text": "How was the defendant on the morning of the rally?",
                 "answer": "Angrier than I've ever seen him. He kept saying 'they're killing this town'. I drove him in.",
                 "helps": "PROSECUTOR"},
                {"id": "W17_Q2", "text": "Did he say anything about the councillors?",
                 "answer": "He said, 'If they vote yes, they'll have to look us in the eye inside that building.' I didn't think much of it then.",
                 "helps": "PROSECUTOR"},
                {"id": "W17_Q3", "text": "Would he ever tell people to break in?",
                 "answer": "Never. Tomas has been arrested twice for sit-ins and both times he went quietly. He's stubborn, not violent.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W18", "name": "Officer Tom Ruud",
            "description": "Guard at the Hall's east service door. Injured during the breach.",
            "questions": [
                {"id": "W18_Q1", "text": "When was the east door forced?",
                 "answer": "14:52. I radioed it in. The march hadn't even left the square - I could hear the speech still going.",
                 "helps": "DEFENDANT"},
                {"id": "W18_Q2", "text": "Who forced it?",
                 "answer": "A tight group, maybe twenty, all in black. They had a printout of the corridors. That's not a crowd that got carried away.",
                 "helps": "DEFENDANT"},
                {"id": "W18_Q3", "text": "Did you see any union marshals or vests?",
                 "answer": "None at the east door. The yellow vests showed up at the front steps a good fifteen minutes later.",
                 "helps": "DEFENDANT"},
            ],
        },
        {
            "id": "W19", "name": "Nils Berg",
            "description": "Runs the 'Harrow Unfiltered' channel. Streamed from inside the crowd.",
            "questions": [
                {"id": "W19_Q1", "text": "What does your footage show at the steps?",
                 "answer": "People chanting 'take it back' and shoving the doors, with his face on half the placards.",
                 "helps": "PROSECUTOR"},
                {"id": "W19_Q2", "text": "What was the defendant doing when the march arrived?",
                 "answer": "Pointing at the Hall and shouting into his megaphone. You can't hear the words, but it's his arm out front.",
                 "helps": "PROSECUTOR"},
                {"id": "W19_Q3", "text": "When did your stream start?",
                 "answer": "14:58. I missed the start of the speech and anything that happened at the side of the building.",
                 "helps": "NEUTRAL"},
            ],
        },
        {
            "id": "W20", "name": "Mayor Elin Strand",
            "description": "Mayor of Harrow. Spoke to the defendant on the morning of the rally.",
            "questions": [
                {"id": "W20_Q1", "text": "What did the defendant tell you that morning?",
                 "answer": "He called me himself: 'It'll be loud, Elin, but it won't be violent. You have my word.'",
                 "helps": "DEFENDANT"},
                {"id": "W20_Q2", "text": "Did you ask him to change his plans?",
                 "answer": "I asked him to keep the march in the square during the vote. He refused.",
                 "helps": "PROSECUTOR"},
                {"id": "W20_Q3", "text": "Did the city have any warnings before the rally?",
                 "answer": "Police intelligence flagged the Ironside group two days before. Nobody passed it to the union. That's on us.",
                 "helps": "DEFENDANT"},
            ],
        },
    ],

    # -------------------------
    # MAP (public facts only)
    # -------------------------
    map={
        "size": [540, 320],
        "lines": [
            {"text": "(not to scale)", "at": [60, 316]},
            {"points": [[200, 210], [385, 210], [385, 190]], "style": "dashed"},
            {"text": "March route, 300 m", "at": [270, 232]},
            {"text": "Council Road", "at": [470, 232]},
        ],
        "elements": [
            # labeled by the line text below it, so the march route can run along it
            {"id": "council_road", "name": "Council Road", "label": "", "type": "road", "rect": [200, 200, 340, 20]},
            {"id": "service_lane", "name": "Service lane", "label": "Lane", "type": "road", "rect": [504, 0, 36, 200]},
            {"id": "square", "name": "Halvard Square", "type": "area", "rect": [20, 150, 180, 150],
             "note": "Permitted rally, roughly 4,000 people, 13:30 - 15:10."},
            {"id": "stage", "name": "Rally stage", "label": "Stage", "type": "furniture", "rect": [60, 260, 70, 16],
             "note": "Reyner spoke here from 14:20 and finished at 15:00."},
            # no label: the rooms inside name themselves
            {"id": "council_hall", "name": "Harrow City Council Hall", "label": "", "type": "building",
             "rect": [320, 20, 184, 150]},
            {"id": "chamber", "name": "Council chamber", "type": "room", "rect": [320, 20, 184, 96],
             "note": "The final vote opened at 14:30. Doors damaged, papers and furniture thrown, "
                     "banners reading 'TAKE IT BACK' left inside."},
            {"id": "entrance_hall", "name": "Entrance hall", "type": "room", "rect": [320, 116, 124, 54]},
            {"id": "service_corridor", "name": "Service corridor", "label": "Service", "type": "room",
             "rect": [444, 116, 60, 54]},
            {"id": "front_steps", "name": "Front steps", "label": "Steps", "type": "area", "rect": [350, 170, 70, 30],
             "note": "The permitted march route ended here. Crowd surge at 15:06."},
            {"id": "main_entrance", "name": "Main entrance", "type": "door", "rect": [370, 166, 30, 8]},
            {"id": "chamber_doors", "name": "Chamber doors", "type": "door", "rect": [366, 112, 30, 8],
             "note": "Damaged in the breach."},
            {"id": "corridor_door", "name": "Service corridor door", "type": "door", "rect": [440, 131, 8, 24]},
            {"id": "corridor_chamber_door", "name": "Chamber service door", "type": "door", "rect": [462, 112, 24, 8]},
            {"id": "east_door", "name": "East service door", "type": "door", "rect": [500, 132, 8, 24],
             "note": "Forced with pry bars at 14:52. Pry bars and bolt cutters were left behind."},
        ],
        "travel": [
            {"from": "stage", "to": "front_steps", "mode": "walk", "time": "about 4 min (300 m)"},
        ],
    },
)
