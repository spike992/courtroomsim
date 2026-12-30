extends Node
## Steam integration (GodotSteam GDExtension 4.24, Steamworks SDK 1.65).
##
## Steam is optional: if the Steam client isn't running, or the extension
## can't load, `steam_enabled` stays false and the game runs exactly as it
## does without Steam. Lobbies, rematch and voice stay on our own server;
## Steam is only used for the player's name and for friend invites through
## Rich Presence (no Steam lobbies, no Steam networking).
##
## The `Steam` singleton is looked up through Engine instead of being named
## directly, so this script still compiles if the extension is missing.

const APP_ID := 5878610

## Rich Presence "connect" string, also what Steam puts on the command line
## when a friend's invite starts the game:  +plead_join <room code> [<password>]
## The password is hex-encoded (letters and digits only, so no layer between
## Steam and us can split or unescape it), and only ever sent in direct invites.
const JOIN_FLAG := "+plead_join"

var steam_enabled := false
var steam_id := 0
var persona_name := ""

var _steam: Object = null      # GodotSteam's "Steam" singleton, once it's running
var _presence_set := false     # rich presence is showing a room right now
var _pending_join := {}        # {room, password} from an invite, waiting to be joined
var _routing_join := false     # already sent the player to the Play screen for it

func _ready() -> void:
	if not Engine.has_singleton("Steam"):
		push_warning("[Steam] GodotSteam extension not loaded; running without Steam.")
		return
	var steam: Object = Engine.get_singleton("Steam")

	# embed_callbacks = false: we call run_callbacks() ourselves in _process
	var result: Dictionary = steam.steamInitEx(APP_ID, false)
	var ok := ClassDB.class_get_integer_constant("Steam", "STEAM_API_INIT_RESULT_OK")
	if int(result.get("status", -1)) != ok:
		push_warning("[Steam] Init failed (status %s): %s Running without Steam." % [
			result.get("status", "?"), result.get("verbal", "")])
		return

	_steam = steam
	steam_enabled = true
	steam_id = _steam.getSteamID()
	persona_name = _steam.getPersonaName()
	print("[Steam] Ready: %s (%d)" % [persona_name, steam_id])

	# a friend's invite / "Join Game" while we're already running
	_steam.connect("join_game_requested", _on_join_game_requested)
	NetworkManager.message_received.connect(_on_server_message)
	_steam.clearRichPresence()
	# ...or an invite that launched the game
	_read_launch_join()

func _process(_delta: float) -> void:
	if not steam_enabled:
		return
	_steam.run_callbacks()
	# every way out of a room clears GameState.room_code; follow it
	if _presence_set and GameState.room_code == "":
		_clear_presence()
	if not _pending_join.is_empty():
		_try_pending_join()

func _exit_tree() -> void:
	if steam_enabled:
		_steam.clearRichPresence()
		_steam.steamShutdown()
		steam_enabled = false

# --------------------------------------------------
# Rich Presence: what friends see, and their "Join Game" button
# --------------------------------------------------

func _on_server_message(msg: Dictionary) -> void:
	var p: Dictionary = msg.get("payload", {})
	match msg.get("type", ""):
		"PLAYER_LIST_UPDATE":
			var room := str(p.get("room_code", GameState.room_code))
			if room == "":
				return
			var count: int = p.get("players", []).size()
			if str(p.get("room_status", "LOBBY")) == "LOBBY":
				# friends can only hop in through the friends list if it's open and
				# has a free seat; password rooms are invite-only
				var joinable := count < 3 and GameState.room_password == ""
				# public presence never carries the password: only invites do
				_set_presence("#Status_Lobby", count, _connect_string(room, "") if joinable else "")
			else:
				_set_presence("#Status_Trial", count, "")
		"PHASE_CHANGE":
			if GameState.room_code != "":
				_set_presence("#Status_Trial", 3, "")

## Rich Presence keys we set (all visible to every Steam friend):
##   steam_display  a token from steam/rich_presence_english.vdf (friends list text)
##   players        filled into that token as %players%
##   status         the same text in plain English (Steam's "view game info")
##   connect        the Join Game string, or "" for none (never has a password)
const STATUS_TEXT := {"#Status_Lobby": "In a lobby (%d/3)", "#Status_Trial": "In a trial"}

func _set_presence(token: String, players: int, connect: String) -> void:
	_steam.setRichPresence("players", str(players))
	_steam.setRichPresence("steam_display", token)
	var text: String = STATUS_TEXT[token]
	_steam.setRichPresence("status", text % players if "%d" in text else text)
	_steam.setRichPresence("connect", connect)   # "" removes the Join Game button
	_presence_set = true

func _clear_presence() -> void:
	_steam.clearRichPresence()
	_presence_set = false

func _connect_string(room: String, password: String) -> String:
	var s := "%s %s" % [JOIN_FLAG, room]
	if password != "":
		s += " " + password.to_utf8_buffer().hex_encode()
	return s

## Opens the Steam overlay's invite dialog for the room we're in. Invites go
## to one friend at a time, so they carry the room password too.
## (The overlay may not open when running from the Godot editor.)
func invite_friends() -> void:
	if not steam_enabled or GameState.room_code == "":
		return
	_steam.activateGameOverlayInviteDialogConnectString(
		_connect_string(GameState.room_code, GameState.room_password))

# --------------------------------------------------
# Joining from an invite
# --------------------------------------------------

func _on_join_game_requested(_friend_id: int, connect: String) -> void:
	_queue_join(connect, "invite")

func _read_launch_join() -> void:
	# Steam appends the connect string to the command line when an invite starts the game
	var args := " ".join(OS.get_cmdline_args())
	var launch: String = _steam.getLaunchCommandLine()
	for source in [args, launch]:
		if JOIN_FLAG in source:
			_queue_join(source, "launch")
			return

func _queue_join(text: String, from: String) -> void:
	var parts := text.strip_edges().split(" ", false)
	var i := parts.find(JOIN_FLAG)
	if i < 0 or i + 1 >= parts.size():
		push_warning("[Steam] Ignoring join request without a room: %s" % text)
		return
	var password := ""
	if i + 2 < parts.size() and not parts[i + 2].begins_with("+"):
		password = parts[i + 2].hex_decode().get_string_from_utf8()
	_pending_join = {"room": parts[i + 1].to_upper(), "password": password}
	_routing_join = false
	print("[Steam] Join requested (%s): room %s" % [from, parts[i + 1]])

func _try_pending_join() -> void:
	# wait until we're connected and have a name (first launch asks for one)
	if not NetworkManager.is_open() or GameState.username.strip_edges() == "":
		return
	if _pending_join.room == GameState.room_code:
		_pending_join = {}
		return
	var scene := get_tree().current_scene
	var path := scene.scene_file_path if scene else ""
	if path in ["res://scenes/Boot.tscn", ""]:
		return
	# never pull someone out of a running trial
	if path in ["res://scenes/GameScreen.tscn", "res://scenes/RoleRevealScreen.tscn"]:
		print("[Steam] Ignoring join request during a trial.")
		_pending_join = {}
		return
	# the Play screen picks it up and joins through the normal Join by Code flow
	if not _routing_join:
		_routing_join = true
		SceneRouter.goto("play")

## Called by the Play screen: the invite to join, if there is one (then forgotten).
func take_pending_join() -> Dictionary:
	var j := _pending_join
	_pending_join = {}
	_routing_join = false
	return j
