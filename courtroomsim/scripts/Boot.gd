extends Control
## Title / boot screen. Collects a player name on first launch,
## connects to the server, and routes to the main menu once connected.

@onready var status: Label        = $Center/VBox/Status
@onready var name_panel: VBoxContainer = $Center/VBox/NamePanel
@onready var name_input: LineEdit = $Center/VBox/NamePanel/NameInput
@onready var continue_btn: Button = $Center/VBox/NamePanel/ContinueBtn
@onready var retry_btn: Button    = $Center/VBox/RetryBtn

const CONNECT_TIMEOUT := 5.0

func _ready() -> void:
	GameState.load_profile()

	name_panel.visible = false
	retry_btn.visible = false
	continue_btn.pressed.connect(_on_continue)
	name_input.text_submitted.connect(func(_t): _on_continue())
	retry_btn.pressed.connect(_start_connect)
	NetworkManager.connected_to_server.connect(_on_connected)

	if GameState.username.strip_edges() == "":
		_show_name_entry()
	else:
		_start_connect()

func _show_name_entry() -> void:
	status.text = "Welcome to Plead the Fib"
	name_panel.visible = true
	# no saved name yet: suggest the Steam name (still editable, cut to the name limit)
	if name_input.text.strip_edges() == "" and SteamManager.steam_enabled:
		name_input.text = SteamManager.persona_name.strip_edges().left(name_input.max_length)
		name_input.caret_column = name_input.text.length()
	name_input.grab_focus()

func _on_continue() -> void:
	var n := name_input.text.strip_edges()
	if n == "":
		status.text = "Please enter a name"
		return
	GameState.username = n
	GameState.save_profile()
	name_panel.visible = false
	_start_connect()

func _start_connect() -> void:
	retry_btn.visible = false
	status.text = "Connecting to server..."
	if NetworkManager.is_open():
		_on_connected()
		return
	NetworkManager.reconnect()
	var t := get_tree().create_timer(CONNECT_TIMEOUT)
	t.timeout.connect(_on_timeout)

func _on_connected() -> void:
	if not is_inside_tree():
		return
	status.text = "Connected"
	SceneRouter.goto("menu")

func _on_timeout() -> void:
	if NetworkManager.is_open():
		return
	status.text = "Server offline"
	retry_btn.visible = true
