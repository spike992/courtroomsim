extends Node

func _ready() -> void:
	NetworkManager.message_received.connect(_on_message)

func _on_message(msg: Dictionary) -> void:
	var t: String = msg.get("type", "")
	var p: Dictionary = msg.get("payload", {})

	match t:
		"CONNECT_OK":
			GameState.client_id = p.get("client_id", "")

		"PLAYER_LIST_UPDATE":
			GameState.last_player_list = p
			GameState.players_by_role.clear()
			GameState.appearance_by_role.clear()
			for player in p.get("players", []):
				var r = player.get("role")
				if r != null and r != "":
					GameState.players_by_role[r] = player.get("username", "?")
					GameState.appearance_by_role[r] = player.get("appearance", {})

		"ROLE_ASSIGN":
			GameState.role = p.get("role", "")
			SceneRouter.goto("role_reveal")

		"CASE_ASSIGNED":
			GameState.case_payload = p
			GameState.case_id = p.get("case_id", "")
			GameState.questions_pool = p.get("questions_pool", [])
			GameState.witness_pool = p.get("witness_pool", [])
			GameState.called_witnesses = {}

		"PHASE_CHANGE":
			var phase: String = p.get("phase", "")
			GameState.current_phase = phase
			var current := get_tree().current_scene
			if current == null or current.scene_file_path != "res://scenes/GameScreen.tscn":
				SceneRouter.goto("game")

		"GAME_RESULT":
			GameState.game_result = p
			SceneRouter.goto("verdict")

		"REMATCH":
			# host reset the room; everyone returns to the lobby for another game
			GameState.game_result = {}
			GameState.current_phase = ""
			GameState.openings = {}
			GameState.evidence = []
			GameState.witness_pool = []
			GameState.called_witnesses = {}
			SceneRouter.goto("lobby")
