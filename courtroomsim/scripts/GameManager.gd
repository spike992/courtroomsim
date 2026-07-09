extends Node

func _ready() -> void:
	NetworkManager.message_received.connect(_on_message)

func _on_message(msg: Dictionary) -> void:
	var t: String = msg.get("type", "")
	var p: Dictionary = msg.get("payload", {})

	match t:
		"PLAYER_LIST_UPDATE":
			GameState.players_by_role.clear()
			for player in p.get("players", []):
				var r = player.get("role")
				if r != null and r != "":
					GameState.players_by_role[r] = player.get("username", "?")

		"ROLE_ASSIGN":
			GameState.role = p.get("role", "")
			get_tree().change_scene_to_file("res://scenes/RoleRevealScreen.tscn")

		"CASE_ASSIGNED":
			GameState.case_payload = p
			GameState.case_id = p.get("case_id", "")
			GameState.questions_pool = p.get("questions_pool", [])
			GameState.my_witnesses = p.get("witnesses", [])

		"PHASE_CHANGE":
			var phase: String = p.get("phase", "")
			GameState.current_phase = phase
			var current := get_tree().current_scene
			if current == null or current.scene_file_path != "res://scenes/GameScreen.tscn":
				get_tree().change_scene_to_file("res://scenes/GameScreen.tscn")

		"GAME_RESULT":
			GameState.game_result = p
			get_tree().change_scene_to_file("res://scenes/game_result.tscn")
