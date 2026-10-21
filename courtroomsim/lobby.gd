extends Control

@onready var status_label: Label = $MarginContainer/VBoxContainer/StatusLabel
@onready var username_input: LineEdit = $MarginContainer/VBoxContainer/HBoxContainer/UsernameInput
@onready var room_input: LineEdit = $MarginContainer/VBoxContainer/HBoxContainer/RoomInput
@onready var join_btn: Button = $MarginContainer/VBoxContainer/JoinBtn
@onready var player_list: ItemList = $MarginContainer/VBoxContainer/PlayerList
@onready var judge_btn: Button = $MarginContainer/VBoxContainer/RoleButtons/JudgeBtn
@onready var prosecutor_btn: Button = $MarginContainer/VBoxContainer/RoleButtons/ProsecutorBtn
@onready var defendant_btn: Button = $MarginContainer/VBoxContainer/RoleButtons/DefendantBtn
@onready var voice_toggle: CheckButton = $MarginContainer/VBoxContainer/VoiceToggle
@onready var witness_slider: HSlider = $MarginContainer/VBoxContainer/WitnessBiasRow/WitnessBiasSlider
@onready var witness_value: Label = $MarginContainer/VBoxContainer/WitnessBiasRow/WitnessBiasValue
@onready var start_btn: Button = $MarginContainer/VBoxContainer/StartBtn
@onready var leave_btn: Button = $MarginContainer/VBoxContainer/LeaveBtn
@onready var char_bar: HBoxContainer = $MarginContainer/VBoxContainer/CharacterBar
@onready var join_row: HBoxContainer = $MarginContainer/VBoxContainer/HBoxContainer
@onready var room_id_value: Label = $MarginContainer/VBoxContainer/RoomBar/RoomIdValue
@onready var copy_btn: Button = $MarginContainer/VBoxContainer/RoomBar/CopyBtn

func _ready() -> void:
	NetworkManager.connected_to_server.connect(func(): status_label.text = "Connected to server")
	NetworkManager.message_received.connect(_on_message)
	join_btn.pressed.connect(_on_join_pressed)
	judge_btn.pressed.connect(func(): _select_role("JUDGE"))
	prosecutor_btn.pressed.connect(func(): _select_role("PROSECUTOR"))
	defendant_btn.pressed.connect(func(): _select_role("DEFENDANT"))
	voice_toggle.toggled.connect(func(on): NetworkManager.send("SET_VOICE_CHAT", {"enabled": on}))
	witness_slider.value_changed.connect(_on_witness_bias_changed)
	start_btn.pressed.connect(func(): NetworkManager.send("START_GAME", {}))
	start_btn.visible = false
	leave_btn.pressed.connect(_on_leave_pressed)
	copy_btn.pressed.connect(_on_copy)

	# we always arrive here already joined (from the Play screen)
	if GameState.room_code != "":
		_enter_room()

func _on_copy() -> void:
	DisplayServer.clipboard_set(GameState.room_code)
	status_label.text = "Room ID copied to clipboard"

func _enter_room() -> void:
	join_row.visible = false
	join_btn.visible = false
	leave_btn.visible = true
	room_id_value.text = GameState.room_code
	var rname: String = str(GameState.last_player_list.get("room_name", ""))
	status_label.text = "Room: %s" % (rname if rname != "" else GameState.room_code)
	if not GameState.last_player_list.is_empty():
		_handle_player_list(GameState.last_player_list)
	elif not GameState.players_by_role.is_empty():
		_restore_from_state()

func _on_join_pressed() -> void:
	var username := username_input.text.strip_edges()
	var room := room_input.text.strip_edges().to_upper()
	if username.is_empty() or room.is_empty():
		status_label.text = "Enter username and room code"
		return
	GameState.username = username
	GameState.room_code = room
	NetworkManager.send("JOIN_ROOM", {"room_code": room, "username": username})
	status_label.text = "Joining %s..." % room

func _on_leave_pressed() -> void:
	GameState.role = ""
	GameState.room_code = ""
	GameState.is_host = false
	GameState.players_by_role.clear()
	GameState.last_player_list = {}
	# reconnecting drops us from the room server-side (disconnect => removed)
	NetworkManager.reconnect()
	SceneRouter.goto("menu")

func _on_witness_bias_changed(value: float) -> void:
	witness_value.text = "%d%%" % int(value)
	GameState.witness_bias = int(value)
	NetworkManager.send("SET_WITNESS_BIAS", {"value": int(value)})

func _sync_witness_bias(bias: int) -> void:
	GameState.witness_bias = bias
	witness_slider.set_block_signals(true)
	witness_slider.value = bias
	witness_slider.set_block_signals(false)
	witness_value.text = "%d%%" % bias
	witness_slider.editable = GameState.is_host

func _select_role(role: String) -> void:
	if GameState.role == role:
		GameState.role = ""
		NetworkManager.send("SELECT_ROLE", {"role": ""})
	else:
		GameState.role = role
		NetworkManager.send("SELECT_ROLE", {"role": role})

func _on_message(msg: Dictionary) -> void:
	var t: String = msg.get("type", "")
	var p: Dictionary = msg.get("payload", {})
	match t:
		"CONNECT_OK":
			GameState.client_id = p.get("client_id", "")
		"ROOM_JOINED":
			status_label.text = "Joined room %s" % p.get("room_id", "")
			join_btn.visible = false
			leave_btn.visible = true
		"PLAYER_LIST_UPDATE":
			_handle_player_list(p)
		"ERROR":
			status_label.text = "Error: %s" % p.get("reason", "unknown")

func _restore_from_state() -> void:
	status_label.text = "Room: %s  |  Playing as: %s" % [GameState.room_code, GameState.username]
	username_input.text = GameState.username
	room_input.text = GameState.room_code
	join_btn.visible = false
	leave_btn.visible = true
	player_list.clear()
	var roles := {}
	for role in GameState.players_by_role:
		var uname: String = GameState.players_by_role[role]
		player_list.add_item("%s [%s]" % [uname, role])
		roles[role] = true
	char_bar.update_from_players(_players_array_from_state())
	_sync_witness_bias(GameState.witness_bias)
	start_btn.visible = GameState.is_host
	start_btn.disabled = not (roles.has("JUDGE") and roles.has("PROSECUTOR") and roles.has("DEFENDANT"))
	for btn_data in [["JUDGE", judge_btn], ["PROSECUTOR", prosecutor_btn], ["DEFENDANT", defendant_btn]]:
		var role: String = btn_data[0]
		var btn: Button = btn_data[1]
		var mine := (GameState.role == role)
		btn.disabled = roles.has(role) and not mine
		btn.modulate = Color(1, 1, 0.3) if mine else Color.WHITE

func _players_array_from_state() -> Array:
	var arr := []
	for role in GameState.players_by_role:
		arr.append({"username": GameState.players_by_role[role], "role": role})
	return arr

func _handle_player_list(p: Dictionary) -> void:
	player_list.clear()
	var players: Array = p.get("players", [])
	for player in players:
		var role: String = player.get("role") if player.get("role") else "—"
		player_list.add_item("%s [%s]" % [player.get("username", "?"), role])
	char_bar.update_from_players(players)

	GameState.is_host = (GameState.client_id == p.get("host_id", ""))
	start_btn.visible = GameState.is_host

	var roles := {}
	for player in players:
		if player.get("role"):
			roles[player.get("role")] = true
	start_btn.disabled = not (roles.has("JUDGE") and roles.has("PROSECUTOR") and roles.has("DEFENDANT"))

	voice_toggle.set_block_signals(true)
	voice_toggle.button_pressed = p.get("settings", {}).get("voice_chat_enabled", false)
	voice_toggle.set_block_signals(false)
	voice_toggle.disabled = not GameState.is_host

	_sync_witness_bias(int(p.get("settings", {}).get("witness_bias", 50)))

	for btn_data in [["JUDGE", judge_btn], ["PROSECUTOR", prosecutor_btn], ["DEFENDANT", defendant_btn]]:
		var role: String = btn_data[0]
		var btn: Button = btn_data[1]
		var mine := (GameState.role == role)
		var taken := roles.has(role) and not mine
		btn.disabled = taken
		btn.modulate = Color(1, 1, 0.3) if mine else Color.WHITE
