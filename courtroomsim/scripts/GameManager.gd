extends Node

func _ready() -> void:
	NetworkManager.message_received.connect(_on_message)

func _on_message(msg: Dictionary) -> void:
	var t: String = msg.get("type", "")
	var p: Dictionary = msg.get("payload", {})

	match t:
		"ROLE_ASSIGN":
			GameState.role = p.get("role", "")
			get_tree().change_scene_to_file("res://scenes/role_reveal.tscn")

		"CASE_ASSIGNED":
			GameState.case_payload = p
			GameState.questions_pool = p.get("questions_pool", [])

		"PHASE_CHANGE":
			match p.get("phase", ""):
				"OPENING":  get_tree().change_scene_to_file("res://scenes/opening.tscn")
				"EVIDENCE": get_tree().change_scene_to_file("res://scenes/evidence.tscn")
				"DEBATE":   get_tree().change_scene_to_file("res://scenes/debate.tscn")
				"VERDICT":  get_tree().change_scene_to_file("res://scenes/verdict.tscn")

		"GAME_RESULT":
			GameState.game_result = p
			get_tree().change_scene_to_file("res://scenes/game_result.tscn")
