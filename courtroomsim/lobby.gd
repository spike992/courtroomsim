extends Control
## Lobby: seat cards (Judge / Prosecutor / Defendant), per-player ready,
## host-gated start, host-only settings, clean leave.

@onready var title: Label        = $Scroll/Margin/VBox/TitleLabel
@onready var status_label: Label = $Scroll/Margin/VBox/StatusLabel
@onready var room_id_value: Label = $Scroll/Margin/VBox/RoomBar/RoomIdValue
@onready var copy_btn: Button    = $Scroll/Margin/VBox/RoomBar/CopyBtn
@onready var invite_btn: Button  = $Scroll/Margin/VBox/RoomBar/InviteBtn
@onready var ready_btn: CheckButton = $Scroll/Margin/VBox/ReadyBtn
@onready var voice_toggle: CheckButton = $Scroll/Margin/VBox/SettingsPanel/VoiceToggle
@onready var case_picker: OptionButton = $Scroll/Margin/VBox/SettingsPanel/CaseRow/CasePicker
@onready var start_btn: Button   = $Scroll/Margin/VBox/StartBtn
@onready var leave_btn: Button   = $Scroll/Margin/VBox/LeaveBtn
@onready var character_btn: Button = $Scroll/Margin/VBox/CharacterBtn

const ROLES := ["JUDGE", "PROSECUTOR", "DEFENDANT"]
const SEAT_NODE := {"JUDGE": "JudgeSeat", "PROSECUTOR": "ProsecutorSeat", "DEFENDANT": "DefendantSeat"}
var _seats := {}   # role -> {occupant: Label, ready: Label, btn: Button}

func _ready() -> void:
	for role in ROLES:
		var base := $Scroll/Margin/VBox/Seats.get_node(SEAT_NODE[role]).get_node("VBox")
		_seats[role] = {
			"portrait": base.get_node("Portrait"),
			"occupant": base.get_node("Occupant"),
			"ready": base.get_node("Ready"),
			"btn": base.get_node("SeatBtn"),
		}
		_seats[role]["btn"].pressed.connect(_on_seat_pressed.bind(role))

	NetworkManager.message_received.connect(_on_message)
	copy_btn.pressed.connect(_on_copy)
	# Steam overlay invite (only when running through Steam)
	invite_btn.visible = SteamManager.steam_enabled
	invite_btn.pressed.connect(SteamManager.invite_friends)
	ready_btn.toggled.connect(func(on): NetworkManager.send("SET_READY", {"ready": on}))
	voice_toggle.toggled.connect(func(on): NetworkManager.send("SET_VOICE_CHAT", {"enabled": on}))
	case_picker.item_selected.connect(_on_case_selected)
	start_btn.pressed.connect(func(): NetworkManager.send("START_GAME", {}))
	leave_btn.pressed.connect(_on_leave_pressed)
	character_btn.pressed.connect(func():
		GameState.character_return = "lobby"
		SceneRouter.goto("character")
	)

	room_id_value.text = GameState.room_code
	if not GameState.last_player_list.is_empty():
		_render(GameState.last_player_list)

# --------------------------------------------------

func _on_message(msg: Dictionary) -> void:
	var p: Dictionary = msg.get("payload", {})
	match msg.get("type", ""):
		"PLAYER_LIST_UPDATE":
			_render(p)
		"ERROR":
			status_label.text = _err_text(p.get("reason", "unknown"))

func _on_seat_pressed(role: String) -> void:
	# clicking your own seat leaves it; clicking an empty seat takes it
	if GameState.role == role:
		NetworkManager.send("SELECT_ROLE", {"role": ""})
	else:
		NetworkManager.send("SELECT_ROLE", {"role": role})

func _on_copy() -> void:
	DisplayServer.clipboard_set(GameState.room_code)
	status_label.text = "Room ID copied to clipboard"

func _on_leave_pressed() -> void:
	NetworkManager.send("LEAVE_ROOM", {})
	GameState.role = ""
	GameState.room_code = ""
	GameState.is_host = false
	GameState.players_by_role.clear()
	GameState.last_player_list = {}
	SceneRouter.goto("menu")

func _on_case_selected(index: int) -> void:
	NetworkManager.send("SET_CASE", {"case_id": str(case_picker.get_item_metadata(index))})

# --------------------------------------------------

func _render(p: Dictionary) -> void:
	var players: Array = p.get("players", [])
	var host_id: String = str(p.get("host_id", ""))
	GameState.is_host = (GameState.client_id == host_id)

	var rname: String = str(p.get("room_name", ""))
	title.text = rname if rname != "" else "Lobby"
	room_id_value.text = str(p.get("room_code", GameState.room_code))

	# index players by role, and find myself
	var by_role := {}
	var me := {}
	for pl in players:
		var r = pl.get("role")
		if r:
			by_role[r] = pl
		if str(pl.get("id", "")) == GameState.client_id:
			me = pl
	GameState.role = str(me.get("role", "")) if me else ""

	# seat cards
	for role in ROLES:
		var seat = _seats[role]
		if by_role.has(role):
			var occ = by_role[role]
			seat["portrait"].texture = Characters.texture_for_appearance(occ.get("appearance", {}))
			seat["occupant"].text = str(occ.get("username", "?"))
			seat["ready"].text = "✓ Ready" if occ.get("ready", false) else "not ready"
			if GameState.role == role:
				seat["btn"].text = "Leave seat"
				seat["btn"].disabled = false
			else:
				seat["btn"].text = "Taken"
				seat["btn"].disabled = true
		else:
			seat["portrait"].texture = null
			seat["occupant"].text = "Empty"
			seat["ready"].text = " "
			# can't take a new seat while readied in another
			seat["btn"].text = "Take seat"
			seat["btn"].disabled = (GameState.role != "" and bool(me.get("ready", false)))

	# ready toggle (enabled only once seated)
	ready_btn.disabled = (GameState.role == "")
	ready_btn.set_block_signals(true)
	ready_btn.button_pressed = bool(me.get("ready", false)) if me else false
	ready_btn.set_block_signals(false)

	# host-only settings
	var settings: Dictionary = p.get("settings", {})
	voice_toggle.set_block_signals(true)
	voice_toggle.button_pressed = settings.get("voice_chat_enabled", false)
	voice_toggle.set_block_signals(false)
	voice_toggle.disabled = not GameState.is_host
	_sync_case_picker(p.get("cases", []), str(settings.get("case_id", "")))

	# start button (host only, all seated + all ready)
	var all_seated := by_role.size() == 3
	var all_ready := players.size() == 3 and players.all(func(x): return x.get("ready", false))
	start_btn.visible = GameState.is_host
	start_btn.disabled = not (all_seated and all_ready)

	if status_label.text == "" or status_label.text.begins_with("Room"):
		status_label.text = "Waiting for players..." if not (all_seated and all_ready) else "Ready to start!"

## Case dropdown: "Random case" first, then every case title. Only the host can change it.
func _sync_case_picker(cases: Array, selected: String) -> void:
	case_picker.set_block_signals(true)
	case_picker.clear()
	case_picker.add_item("Random case")
	case_picker.set_item_metadata(0, "")
	for c in cases:
		case_picker.add_item(str(c.get("title", "")))
		case_picker.set_item_metadata(case_picker.item_count - 1, str(c.get("case_id", "")))
	for i in case_picker.item_count:
		if str(case_picker.get_item_metadata(i)) == selected:
			case_picker.select(i)
	case_picker.set_block_signals(false)
	case_picker.disabled = not GameState.is_host

func _err_text(reason: String) -> String:
	match reason:
		"ROLE_TAKEN": return "That seat is taken."
		"NOT_ALL_READY": return "Everyone must be ready."
		"ROLES_NOT_READY": return "All three seats must be filled."
		"NOT_HOST": return "Only the host can do that."
		"UNKNOWN_CASE": return "That case no longer exists."
		_: return "Error: %s" % reason
