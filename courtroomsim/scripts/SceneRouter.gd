extends Node
## Global scene router with a fade-to-black transition.
## All scene changes in the game should go through SceneRouter.goto(...)
## instead of calling get_tree().change_scene_to_file() directly.

# short name -> scene path, so callers can say goto("menu")
const SCENES := {
	"boot":        "res://scenes/Boot.tscn",
	"menu":        "res://scenes/MainMenu.tscn",
	"play":        "res://scenes/Play.tscn",
	"character":   "res://scenes/CharacterCreate.tscn",
	"lobby":       "res://scenes/lobby.tscn",
	"role_reveal": "res://scenes/RoleRevealScreen.tscn",
	"game":        "res://scenes/GameScreen.tscn",
	"verdict":     "res://scenes/VerdictReveal.tscn",
	"settings":    "res://scenes/Settings.tscn",
	"howto":       "res://scenes/HowToPlay.tscn",
}

var _layer: CanvasLayer
var _fade: ColorRect
var _busy := false
var _pending := ""   # a goto requested while a transition is running (latest wins)
var _pending_fade := 0.0
var _leaving := false   # fading out of the current scene right now

## True while the current scene is already on its way out (e.g. a Steam invite
## is taking the player to the Play screen), so it shouldn't ask to go elsewhere.
func is_leaving() -> bool:
	return _leaving

func _ready() -> void:
	# a top-most black overlay we tween the alpha of
	_layer = CanvasLayer.new()
	_layer.layer = 128
	add_child(_layer)

	_fade = ColorRect.new()
	_fade.color = Color(0, 0, 0, 0)
	_fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layer.add_child(_fade)

## Change to `scene` (a short name from SCENES, or a full res:// path),
## fading out and back in. If called while a transition is already running,
## the request is remembered (latest wins) and applied when it finishes — this
## matters because the server fires ROLE_ASSIGN and PHASE_CHANGE back to back.
## With fade = 0 it's a straight cut: the desk screens (see DeskScreen.gd) share
## one background, so nothing needs hiding.
func goto(scene: String, fade := 0.25) -> void:
	var path: String = SCENES.get(scene, scene)
	if not ResourceLoader.exists(path):
		push_error("SceneRouter: no such scene '%s' (%s)" % [scene, path])
		return

	if _busy:
		_pending = path
		_pending_fade = fade
		return

	_busy = true
	_leaving = true
	_fade.mouse_filter = Control.MOUSE_FILTER_STOP

	if fade > 0.0:
		var tw := create_tween()
		tw.tween_property(_fade, "color:a", 1.0, fade)
		await tw.finished
	else:
		# the old scene goes at once, the new one comes at the end of the frame's
		# processing: start at the beginning of a frame, or an empty one is shown
		await get_tree().process_frame

	# a newer request may have arrived while fading out — the latest one wins
	if _pending != "":
		path = _pending
		_pending = ""

	get_tree().change_scene_to_file(path)
	_leaving = false
	await get_tree().process_frame  # let the new scene build before fading in

	if fade > 0.0:
		var tw2 := create_tween()
		tw2.tween_property(_fade, "color:a", 0.0, fade)
		await tw2.finished

	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_busy = false

	# a request that arrived during fade-in gets its own transition
	if _pending != "":
		var next_scene := _pending
		_pending = ""
		goto(next_scene, _pending_fade)
