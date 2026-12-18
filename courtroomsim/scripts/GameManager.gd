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
			GameState.evidence_hand = p.get("evidence", [])
			GameState.reset_evidence()

		# the evidence record lives in GameState; GameScreen only draws it
		"EVIDENCE_TURN":
			GameState.evidence_turn = p.get("turn", "")
			GameState.evidence_round = int(p.get("round", 1))
			GameState.evidence_rounds = int(p.get("rounds", 2))
			GameState.evidence_presented_this_turn = false

		"EVIDENCE_PRESENTED":
			var entry: Dictionary = p.duplicate()
			entry["explanations"] = []
			GameState.presented_evidence.append(entry)
			GameState.active_evidence_id = str(p.get("evidence", {}).get("id", ""))
			GameState.evidence_presented_this_turn = true

		"EVIDENCE_EXPLAINED":
			for e in GameState.presented_evidence:
				if str(e.get("evidence", {}).get("id", "")) == str(p.get("evidence_id", "")):
					e["explanations"].append(str(p.get("text", "")))

		"EVIDENCE_CLOSED":
			GameState.active_evidence_id = ""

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
			# roles may rotate: the next CASE_ASSIGNED deals a fresh hand
			GameState.evidence_hand = []
			GameState.reset_evidence()
			SceneRouter.goto("lobby")
