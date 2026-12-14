extends Control
## Play screen: create a room, join by ID+password, or browse public rooms.

@onready var status: Label         = $Scroll/VBox/Status
@onready var name_input: LineEdit  = $Scroll/VBox/Create/NameInput
@onready var pw_input: LineEdit    = $Scroll/VBox/Create/PwInput
@onready var public_toggle: CheckButton = $Scroll/VBox/Create/PublicToggle
@onready var create_btn: Button    = $Scroll/VBox/Create/CreateBtn

@onready var id_input: LineEdit    = $Scroll/VBox/JoinById/IdInput
@onready var join_pw_input: LineEdit = $Scroll/VBox/JoinById/JoinPwInput
@onready var join_id_btn: Button   = $Scroll/VBox/JoinById/JoinIdBtn

@onready var refresh_btn: Button   = $Scroll/VBox/Browse/Header/RefreshBtn
@onready var room_list: ItemList   = $Scroll/VBox/Browse/RoomList
@onready var sel_pw: LineEdit       = $Scroll/VBox/Browse/SelPw
@onready var join_sel_btn: Button  = $Scroll/VBox/Browse/JoinSelBtn
@onready var back_btn: Button      = $Scroll/VBox/BackBtn

var _rooms: Array = []
var _selected_id: String = ""
var _join_pw: String = ""   # password we sent; kept for Steam invites once we're in

const ERR_TEXT := {
	"ROOM_NOT_FOUND": "No room with that ID.",
	"WRONG_PASSWORD": "Wrong password.",
	"ROOM_FULL": "That room is full.",
	"ROOM_IN_GAME": "That game has already started.",
	"USERNAME_ALREADY_EXISTS": "Your name is already taken in that room.",
	"MISSING_ROOM_OR_USERNAME": "Missing room or name.",
	"MISSING_USERNAME": "Set a name first (from the menu).",
	"NAME_TOO_LONG": "Your name is too long (20 characters max). Change it from the menu.",
}

func _ready() -> void:
	NetworkManager.message_received.connect(_on_message)
	create_btn.pressed.connect(_on_create)
	join_id_btn.pressed.connect(_on_join_id)
	refresh_btn.pressed.connect(_refresh)
	join_sel_btn.pressed.connect(_on_join_selected)
	room_list.item_selected.connect(_on_room_selected)
	back_btn.pressed.connect(func(): SceneRouter.goto("menu"))

	public_toggle.button_pressed = true
	sel_pw.visible = false
	join_sel_btn.disabled = true
	status.text = "Playing as %s" % GameState.username
	_refresh()

	# a Steam invite brought us here: join that room through the normal join-by-ID flow
	var invite: Dictionary = SteamManager.take_pending_join()
	if not invite.is_empty():
		id_input.text = str(invite.get("room", ""))
		join_pw_input.text = str(invite.get("password", ""))
		_on_join_id()

func _on_create() -> void:
	var rname := name_input.text.strip_edges()
	if rname == "":
		status.text = "Enter a room name"
		return
	NetworkManager.send("CREATE_ROOM", {
		"username": GameState.username,
		"appearance": GameState.appearance(),
		"name": rname,
		"password": pw_input.text,
		"is_public": public_toggle.button_pressed,
	})
	_join_pw = pw_input.text
	status.text = "Creating room..."

func _on_join_id() -> void:
	var rid := id_input.text.strip_edges()
	if rid == "":
		status.text = "Paste a room ID"
		return
	NetworkManager.send("JOIN_ROOM", {
		"room_id": rid,
		"username": GameState.username,
		"appearance": GameState.appearance(),
		"password": join_pw_input.text,
	})
	_join_pw = join_pw_input.text
	status.text = "Joining..."

func _refresh() -> void:
	NetworkManager.send("LIST_ROOMS", {})

func _on_message(msg: Dictionary) -> void:
	var p: Dictionary = msg.get("payload", {})
	match msg.get("type", ""):
		"ROOM_LIST":
			_populate(p.get("rooms", []))
		"ROOM_JOINED":
			GameState.room_code = p.get("room_id", "")
			GameState.room_password = _join_pw
			GameState.role = ""
			SceneRouter.goto("lobby")
		"ERROR":
			status.text = ERR_TEXT.get(p.get("reason", ""), "Error: %s" % p.get("reason", "unknown"))

func _populate(list: Array) -> void:
	_rooms = list
	room_list.clear()
	for r in list:
		var lock: String = "🔒 " if r.get("has_password", false) else ""
		room_list.add_item("%s%s  —  %s   (%d/3)" % [lock, r.get("name", "?"), r.get("host", "?"), r.get("count", 0)])
	_selected_id = ""
	sel_pw.visible = false
	join_sel_btn.disabled = true
	if list.is_empty():
		status.text = "No public rooms. Create one!"

func _on_room_selected(idx: int) -> void:
	if idx < 0 or idx >= _rooms.size():
		return
	var r: Dictionary = _rooms[idx]
	_selected_id = r.get("room_id", "")
	sel_pw.visible = r.get("has_password", false)
	sel_pw.text = ""
	join_sel_btn.disabled = false

func _on_join_selected() -> void:
	if _selected_id == "":
		return
	NetworkManager.send("JOIN_ROOM", {
		"room_id": _selected_id,
		"username": GameState.username,
		"appearance": GameState.appearance(),
		"password": sel_pw.text,
	})
	_join_pw = sel_pw.text
	status.text = "Joining..."
