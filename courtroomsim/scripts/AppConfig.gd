extends Node
## Persistent app settings (user://settings.cfg): audio bus volumes, fullscreen,
## and an optional server URL override. Loaded and applied on boot.

const PATH := "user://settings.cfg"

var master: float = 0.8   # 0..1 linear
var music: float = 0.8
var sfx: float = 0.8
var fullscreen: bool = false
var server_url: String = ""   # blank -> server.cfg, else localhost (editor/debug) or Railway (release); see NetworkManager

func _ready() -> void:
	load_settings()
	apply_audio()
	apply_fullscreen()

func load_settings() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(PATH) != OK:
		return
	master = float(cfg.get_value("audio", "master", master))
	music = float(cfg.get_value("audio", "music", music))
	sfx = float(cfg.get_value("audio", "sfx", sfx))
	fullscreen = bool(cfg.get_value("video", "fullscreen", fullscreen))
	server_url = str(cfg.get_value("net", "server_url", server_url))

func save_settings() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("audio", "master", master)
	cfg.set_value("audio", "music", music)
	cfg.set_value("audio", "sfx", sfx)
	cfg.set_value("video", "fullscreen", fullscreen)
	cfg.set_value("net", "server_url", server_url)
	cfg.save(PATH)

func apply_audio() -> void:
	_apply_bus("Master", master)
	_apply_bus("Music", music)
	_apply_bus("SFX", sfx)

func _apply_bus(bus_name: String, v: float) -> void:
	var idx := AudioServer.get_bus_index(bus_name)
	if idx < 0:
		return
	if v <= 0.0:
		AudioServer.set_bus_mute(idx, true)
	else:
		AudioServer.set_bus_mute(idx, false)
		AudioServer.set_bus_volume_db(idx, linear_to_db(clampf(v, 0.0001, 1.0)))

func apply_fullscreen() -> void:
	DisplayServer.window_set_mode(
		DisplayServer.WINDOW_MODE_FULLSCREEN if fullscreen else DisplayServer.WINDOW_MODE_WINDOWED
	)
