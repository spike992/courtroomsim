class_name MenuFeel
## Every number that decides how the desk screens feel (main menu, Play,
## Character, How to Play, Settings, lobby, role reveal): timings (seconds),
## distances (art pixels) and volumes (dB). Change them here, nowhere else.

const ART := 3.0                 # one art pixel in UI units (5 screen pixels at 1080p)
const DIR := "res://assets/menu/"

# --- hovering a file or card ---
const HOVER_SLIDE := 13.0        # how far a file slides out of the pile
const HOVER_SPEED := 4.2         # spring speed: higher = snappier
const HOVER_BOUNCE := 0.52       # 1 = no overshoot, lower = more overshoot
const PRESS_DEPTH := 2.0         # how far a pressed file sinks
const SHADOW_REST := Vector2(2, 3)
const SHADOW_LIFT := Vector2(5, 7)      # shadow while hovered
const SHADOW_COLOR := Color(0.03, 0.015, 0.04, 0.46)

# --- choosing something: 0 = the click ---
const IMPACT_AT := 0.10          # stamp or gavel hits; sound, ink, shake and dust on this frame
const LEAVE_AT := 0.36           # scene change starts (keep under 0.4)
const QUIT_AT := 0.80            # the game closes (time to read CASE DISMISSED)
const STAMP_HEIGHT := 140.0      # how high above the paper the stamp starts
const STAMP_HOLD := 0.06         # how long it stays pressed on the paper
const STAMP_LIFT := 0.14         # how fast it leaves again...
const STAMP_EXIT := 230.0        # ...and how high (off the screen)
const HIT_KNOCK := 2.0           # how far the file jumps under the stamp
const DUST_FRAME := 0.045        # seconds per frame of the dust puff

# --- screen shake: art pixels, so 1 = 3 px at 1152x648 ---
const STAMP_SHAKE := 1
const GAVEL_SHAKE := 2
const SHAKE_TIME := 0.20
const SHAKE_STEP := 0.030        # seconds between jolts

# --- entrance ---
const INTRO_PLAQUE := 0.24       # plaque falls until the chains catch it
const INTRO_DEAL_START := 0.18
const INTRO_DEAL_GAP := 0.085    # time between two files
const INTRO_DEAL_TIME := 0.19    # flight time of one file
const INTRO_CARD_AT := 0.52      # ID card and gavel arrive

# --- idle ---
const IDLE_MIN := 2.8            # seconds between two small idle movements
const IDLE_MAX := 6.0
const GLINT_TIME := 0.75
const PARALLAX := 3.0            # how far the courtroom shifts with the mouse
const DUST_MOTES := 34
const COURTROOM_TINT := Color(0.47, 0.44, 0.54)   # darkens the background

# --- going from one desk screen to the next (the camera never leaves the desk) ---
const SCREEN_OUT := 0.13         # everything slides off
const SCREEN_IN := 0.20          # the next screen's things slide in...
const SCREEN_GAP := 0.03         # ...one after the other

# --- papers on the desk ---
const SHEET_SWAP := 0.13         # a new sheet is laid down
const PAGE_FRAME := 0.045        # seconds per frame of a turning handbook page
const RING_FRAME := 0.05         # seconds per frame of the red pencil ring
const SLIP_TIME := 0.16          # the Advanced slip comes out from under the form
const SLIDER_KEY_STEP := 5.0     # percent per press of an arrow key
const SAMPLE_AFTER_KEY := 0.30   # the sample sound waits until the arrow keys rest
const DIMMED := Color(0.50, 0.47, 0.58)       # suspects who weren't picked

# --- the docket (Play) ---
const ROOMS_EVERY := 4.0         # seconds between two looks at the public rooms
const ANSWER_WAIT := 6.0         # give up on the server after this long
const ADMIT_HOLD := 0.34         # time to read ADMITTED before the lobby opens

# --- the lobby ---
const SIT_DROP := 16.0           # how far a player drops onto the platform...
const SIT_TIME := 0.11           # ...and how fast
const PLATE_AFTER := 0.10        # then the nameplate is slapped on
const STAND_UP_TIME := 0.22      # jumping down from the platform
const PLATE_FALL := 0.30         # the nameplate drops behind the bench
const LAMP_FLICKER := [0.05, 0.04, 0.06]      # READY: on, off, on, off...
const DOOR_FRAME := 0.06         # seconds per frame of the swinging door
const WALK_TIME := 0.34          # from the door to a place in the hall
const NEWS_HOLD := 2.6           # "Ann joined." and errors, before the usual line returns
const COPIED_HOLD := 1.4         # "Copied!" on the button
const LEAVE_TWICE := 3.0         # Esc has to be pressed again within this time
const PICK_HOLD := 0.22          # the chosen case stays circled, then the list goes away

# --- the role reveal: seconds after the desk has been cleared. From START to the
#     case file takes 5 seconds, as it did when the courtroom had its own intro. ---
const REVEAL_GAVEL := 0.04       # silence in court
const REVEAL_ENVELOPE := 0.34    # the envelope starts to fall...
const REVEAL_FALL := 0.17        # ...and takes this long
const REVEAL_CRACK := 1.02       # the seal breaks
const REVEAL_OPEN := 1.16        # the flap folds up...
const REVEAL_FLAP_FRAME := 0.04  # ...seconds per frame
const REVEAL_RISE := 1.34        # the letter comes out...
const REVEAL_RISE_TIME := 0.30   # ...and takes this long
const REVEAL_ROLE := 1.84        # the seal of your role hits the paper
const REVEAL_GOAL := 2.30        # what you have to do
const REVEAL_END := 4.36         # on to the courtroom
const REVEAL_PATIENCE := 2.0     # the trial still hasn't begun: back to the lobby
const REVEAL_DARK := 0.42        # how dark the room gets before the role (1 = normal)
const REVEAL_SHAKE := 3

# --- name form ---
const FORM_IN := 0.24
const FORM_OUT := 0.15

# --- cursor ---
const CURSOR_SIZE := 1.0         # 1 = same pixel size as the rest of the art

# --- sounds: takes = how many variations (name_1.wav, name_2.wav...),
#     pitch = random +/- amount, gap = shortest time between two plays ---
const SOUNDS := {
	"hover":       {"takes": 4, "db": -9.0,  "pitch": 0.07, "gap": 0.055},
	"press":       {"takes": 4, "db": -7.0,  "pitch": 0.05, "gap": 0.03},
	"stamp":       {"takes": 4, "db": -2.0,  "pitch": 0.04, "gap": 0.0},
	"deal":        {"takes": 3, "db": -9.0,  "pitch": 0.08, "gap": 0.03},
	"type":        {"takes": 4, "db": -9.0,  "pitch": 0.06, "gap": 0.02},
	"gavel":       {"takes": 1, "db": 0.0,   "pitch": 0.02, "gap": 0.0},
	"form_open":   {"takes": 1, "db": -6.0,  "pitch": 0.04, "gap": 0.0},
	"form_close":  {"takes": 1, "db": -7.0,  "pitch": 0.04, "gap": 0.0},
	"plaque_drop": {"takes": 1, "db": -10.0, "pitch": 0.02, "gap": 0.0},
	"page":        {"takes": 3, "db": -6.0,  "pitch": 0.05, "gap": 0.05},
	"pen":         {"takes": 2, "db": -8.0,  "pitch": 0.05, "gap": 0.03},
	"notch":       {"takes": 3, "db": -8.0,  "pitch": 0.03, "gap": 0.035},
	"knock":       {"takes": 1, "db": -5.0,  "pitch": 0.03, "gap": 0.3},
	"sit":         {"takes": 2, "db": -5.0,  "pitch": 0.05, "gap": 0.03},
	"plate":       {"takes": 2, "db": -9.0,  "pitch": 0.05, "gap": 0.03},
	"lamp":        {"takes": 1, "db": -5.0,  "pitch": 0.03, "gap": 0.0},
	"door_open":   {"takes": 1, "db": -8.0,  "pitch": 0.05, "gap": 0.1},
	"door_close":  {"takes": 1, "db": -8.0,  "pitch": 0.05, "gap": 0.1},
	"steps":       {"takes": 2, "db": -8.0,  "pitch": 0.06, "gap": 0.05},
	"seal":        {"takes": 1, "db": -3.0,  "pitch": 0.03, "gap": 0.0},
	"reveal":      {"takes": 1, "db": -2.0,  "pitch": 0.0,  "gap": 0.0},
}
const MURMUR_DB := -14.0
const MURMUR_FADE_IN := 1.6
const MURMUR_FADE_OUT := 0.6
const MURMUR_HUSH := 0.03        # the gavel: silence, short enough to not click
# how loud the murmur is per screen (1 = full); everywhere else it fades out
const MURMUR_SCENES := {
	"res://scenes/MainMenu.tscn": 1.0,
	"res://scenes/Play.tscn": 0.35,          # comes back quietly after the gavel
	"res://scenes/Settings.tscn": 0.8,       # audible, so the Music slider can be judged
	"res://scenes/HowToPlay.tscn": 0.45,
	"res://scenes/CharacterCreate.tscn": 0.45,
	"res://scenes/lobby.tscn": 0.55,         # a full gallery, waiting for the trial
}

static func art(name: String) -> Texture2D:
	var path := DIR + name + ".png"
	if not ResourceLoader.exists(path):
		push_warning("[Menu] Missing art: %s" % path)
		return null
	return load(path)
