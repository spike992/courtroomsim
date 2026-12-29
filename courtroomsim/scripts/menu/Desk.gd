extends Node
## Autoload with the physical side of the UI, for any screen to use:
##   Desk.play("stamp")    a sound from MenuFeel.SOUNDS (survives scene changes)
##   Desk.shake(2)         jolt the screen by that many art pixels
##   Desk.murmur(1.0)      the courtroom murmur, faded to a level (0 = silent)
##   Desk.hand             the hand cursor (see CursorHand.gd)

const VOICES := 3             # overlapping plays of one sound; a 4th reuses the oldest
# where each jolt of a shake goes, scaled by the strength that's left
const JOLTS := [Vector2(0, 1), Vector2(-1, -0.6), Vector2(1, 0.4), Vector2(-0.6, 0.6), Vector2(0.4, -0.4), Vector2(0, 0.4)]

var hand: CursorHand
var _to_warm: Array[String] = []       # files still to load ahead of time
var _warm: Array[Resource] = []        # loaded ones, kept so they stay in memory
var _sounds := {}             # name -> {takes: [AudioStream], voices: [AudioStreamPlayer], next, last, at}
var _murmur: AudioStreamPlayer
var _murmur_level := 0.0
var _murmur_tween: Tween
var _shake_px := 0
var _shake_t := 0.0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for n in MenuFeel.SOUNDS:
		_load_sound(n, MenuFeel.SOUNDS[n])
	_load_murmur()
	hand = CursorHand.new()
	add_child(hand)
	get_tree().scene_changed.connect(_on_scene_changed)
	_plan_warm_up()

# Closing the game mid-sound: stop while Godot still runs a last frame, then give
# the audio thread a moment, or it reports the sounds as leaked.
func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		silence()

func _exit_tree() -> void:
	OS.delay_msec(60)

# Loads the desk screens and their pictures, one file per frame while the game is
# still connecting, so the first visit to a screen is as smooth as the second.
# (load_threaded_request would do it in the background, but leaks on exit.)
func _plan_warm_up() -> void:
	for file in ResourceLoader.list_directory(MenuFeel.DIR):
		if file.ends_with(".png"):
			_to_warm.append(MenuFeel.DIR + file)
	for s in DeskScreen.DESK:
		_to_warm.append(SceneRouter.SCENES[s])

## Cut every sound right now (the game is closing).
func silence() -> void:
	for p in find_children("*", "AudioStreamPlayer", true, false):
		p.stop()

# --------------------------------------------------
# sounds
# --------------------------------------------------

func _load_sound(sound: String, cfg: Dictionary) -> void:
	var s := {"takes": [], "voices": [], "next": 0, "last": -1, "at": -1.0}
	for i in int(cfg.takes):
		var path: String = MenuFeel.DIR + (sound if cfg.takes == 1 else "%s_%d" % [sound, i + 1]) + ".wav"
		if ResourceLoader.exists(path):
			s.takes.append(load(path))
		else:
			push_warning("[Desk] Missing sound: %s" % path)
	for i in VOICES:
		var p := AudioStreamPlayer.new()
		p.bus = &"SFX"
		add_child(p)
		s.voices.append(p)
	_sounds[sound] = s

## Plays a random take, never the same one twice in a row. Calls closer
## together than the sound's `gap` are dropped, so sweeping the mouse over a
## pile of files stays a rustle.
func play(sound: String, pitch := 1.0) -> void:
	var s: Dictionary = _sounds.get(sound, {})
	if s.is_empty() or s.takes.is_empty():
		return
	var cfg: Dictionary = MenuFeel.SOUNDS[sound]
	var now := Time.get_ticks_usec() / 1000000.0
	if s.at >= 0.0 and now - s.at < cfg.gap:
		return
	s.at = now
	var take := randi() % int(s.takes.size())
	if take == s.last:
		take = (take + 1 + randi() % maxi(1, s.takes.size() - 1)) % int(s.takes.size())
	s.last = take
	var p: AudioStreamPlayer = s.voices[s.next]
	s.next = (s.next + 1) % VOICES
	p.stream = s.takes[take]
	p.volume_db = cfg.db
	p.pitch_scale = pitch * randf_range(1.0 - cfg.pitch, 1.0 + cfg.pitch)
	p.play()

# --------------------------------------------------
# courtroom murmur
# --------------------------------------------------

func _load_murmur() -> void:
	_murmur = AudioStreamPlayer.new()
	_murmur.bus = &"Music"
	_murmur.volume_linear = 0.0
	add_child(_murmur)
	var path := MenuFeel.DIR + "murmur_loop.wav"
	if not ResourceLoader.exists(path):
		push_warning("[Desk] Missing sound: %s" % path)
		return
	var stream: AudioStream = load(path)
	if stream is AudioStreamWAV:   # loop the whole file, whatever its import settings say
		stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
		stream.loop_begin = 0
		stream.loop_end = roundi(stream.get_length() * stream.mix_rate)
	elif "loop" in stream:
		stream.loop = true
	_murmur.stream = stream

## Fade the murmur to `level` (1 = full, 0 = silent).
func murmur(level: float, seconds := -1.0) -> void:
	if _murmur.stream == null or is_equal_approx(level, _murmur_level):
		return
	if seconds < 0.0:
		seconds = MenuFeel.MURMUR_FADE_IN if level > _murmur_level else MenuFeel.MURMUR_FADE_OUT
	_murmur_level = level
	if level > 0.0 and not _murmur.playing:
		_murmur.volume_linear = 0.0
		_murmur.play(randf() * _murmur.stream.get_length())
	if _murmur_tween:
		_murmur_tween.kill()
	_murmur_tween = create_tween()
	_murmur_tween.tween_property(_murmur, "volume_linear", level * db_to_linear(MenuFeel.MURMUR_DB), seconds)
	if level <= 0.0:
		_murmur_tween.tween_callback(_murmur.stop)

## The menu starts the murmur; the screens next door keep it, all others end it.
func _on_scene_changed() -> void:
	var scene := get_tree().current_scene
	var path := scene.scene_file_path if scene else ""
	var level: float = MenuFeel.MURMUR_SCENES.get(path, 0.0)
	if path != "res://scenes/MainMenu.tscn" and _murmur_level == 0.0:
		return
	murmur(level)

# --------------------------------------------------
# screen shake
# --------------------------------------------------

## Jolts the whole screen, starting on this very frame.
func shake(art_px: int) -> void:
	_shake_px = art_px
	_shake_t = 0.0
	_apply_shake()

func _process(delta: float) -> void:
	if not _to_warm.is_empty():
		_warm.append(load(_to_warm.pop_front()))
	if _shake_px == 0:
		return
	_shake_t += delta
	_apply_shake()

func _apply_shake() -> void:
	var offset := Vector2.ZERO
	if _shake_t < MenuFeel.SHAKE_TIME:
		var left := 1.0 - _shake_t / MenuFeel.SHAKE_TIME
		var jolt: Vector2 = JOLTS[int(_shake_t / MenuFeel.SHAKE_STEP) % JOLTS.size()]
		offset = (jolt * ceilf(_shake_px * left)).round() * MenuFeel.ART
	else:
		_shake_px = 0
	get_viewport().canvas_transform = Transform2D(0.0, offset)
