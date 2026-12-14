extends Node
## Steam integration (GodotSteam GDExtension 4.24, Steamworks SDK 1.65).
##
## Steam is optional: if the Steam client isn't running, or the extension
## can't load, `steam_enabled` stays false and the game runs exactly as it
## does without Steam. Lobbies, rematch and voice stay on our own server.
##
## The `Steam` singleton is looked up through Engine instead of being named
## directly, so this script still compiles if the extension is missing.

const APP_ID := 5878610

var steam_enabled := false
var steam_id := 0
var persona_name := ""

var _steam: Object = null   # GodotSteam's "Steam" singleton, once it's running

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

func _process(_delta: float) -> void:
	if steam_enabled:
		_steam.run_callbacks()

func _exit_tree() -> void:
	if steam_enabled:
		_steam.steamShutdown()
		steam_enabled = false
