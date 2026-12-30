extends Node

const CODE_LENGTH := 5           # letters in a room code; keep in sync with server/rooms.py

var client_id: String = ""
var username: String = ""
var room_code: String = ""        # what friends type to join: five capitals
var room_password: String = ""   # what we typed to get in; put in Steam invites
var role: String = ""
var phase: String = ""
var is_host: bool = false
var case_payload: Dictionary = {}
var case_id: String = ""
var questions_pool: Array = []
var openings: Dictionary = {}
var evidence: Array = []
var game_result: Dictionary = {}
var players_by_role: Dictionary = {}  # role -> username
var last_player_list: Dictionary = {} # last PLAYER_LIST_UPDATE payload (full snapshot)
var room_name: String = ""
var current_phase: String = ""
var phase_since: int = 0              # Time.get_ticks_msec() when that phase began
var role_revealed: bool = false       # the envelope has told us our role in this game

# witness system
var witness_pool: Array = []          # every witness in the case: {id, name, description}
var called_witnesses: Dictionary = {} # witness_id -> role that called them
var witness_turn: String = ""         # whose turn to call: PROSECUTOR / DEFENDANT / ""
var witness_round: int = 0            # 1..3 during the WITNESS phase

# evidence cards (kept here, not in GameScreen, so the record survives a scene reload)
var evidence_hand: Array = []         # my cards: {id, name, description, image, map_location, shared}
var presented_evidence: Array = []    # the court record: {role, username, turn, evidence: {...}}
var active_evidence_id: String = ""   # the card on show right now, "" if none
var evidence_turn: String = ""        # whose turn to present: PROSECUTOR / DEFENDANT / ""
var evidence_round: int = 0
var evidence_rounds: int = 0
var evidence_presented_this_turn: bool = false   # one card per turn

func reset_evidence() -> void:
	presented_evidence = []
	active_evidence_id = ""
	evidence_turn = ""
	evidence_presented_this_turn = false
	evidence_round = 0
	evidence_rounds = 0

func presented_by(evidence_id: String) -> String:
	for e in presented_evidence:
		if str(e.get("evidence", {}).get("id", "")) == evidence_id:
			return str(e.get("role", ""))
	return ""

# character (cosmetic)
var character: int = 0                  # chosen preset id (see Characters.gd)
var appearance_by_role: Dictionary = {} # role -> appearance dict, for the courtroom panels
var character_return: String = "menu"   # scene the character screen goes back to

func appearance() -> Dictionary:
	return {"preset": character}

# persisted player profile
const PROFILE_PATH := "user://profile.cfg"

func load_profile() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(PROFILE_PATH) == OK:
		username = str(cfg.get_value("profile", "username", ""))
		character = Characters.clamp_id(cfg.get_value("profile", "character", 0))

func save_profile() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("profile", "username", username)
	cfg.set_value("profile", "character", character)
	cfg.save(PROFILE_PATH)
