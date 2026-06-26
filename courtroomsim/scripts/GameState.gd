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
var current_phase: String = ""
