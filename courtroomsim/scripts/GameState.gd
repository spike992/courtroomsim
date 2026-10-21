extends Node

var client_id: String = ""
var username: String = ""
var room_code: String = ""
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

# witness system
var witness_bias: int = 50            # lobby setting (0-100)
var my_witnesses: Array = []          # this player's callable roster (stripped)
var witness_turn: String = ""         # whose turn to call: PROSECUTOR / DEFENDANT / ""

# persisted player profile
const PROFILE_PATH := "user://profile.cfg"

func load_profile() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(PROFILE_PATH) == OK:
		username = str(cfg.get_value("profile", "username", ""))

func save_profile() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("profile", "username", username)
	cfg.save(PROFILE_PATH)
