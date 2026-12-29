extends Control
## Main menu: a judge's bench where every option is a case file. Entry point
## after boot/connect. Feel (timings, distances, volumes): menu/MenuFeel.gd.
## Reusable parts: Desk (sounds, shake, cursor), CaseFile, DeskItem.

const BENCH_TOP := 160          # art px from the top of the stage

@onready var courtroom: Courtroom = $Courtroom
@onready var bench: ArtSprite = $Bench
@onready var under_bench: ColorRect = $UnderBench
@onready var stage: Control = $Stage
@onready var plaque: Plaque = $Stage/Plaque
@onready var card: IdCard = $Stage/IdCard
@onready var gavel: Gavel = $Stage/Gavel
@onready var play_file: CaseFile = $Stage/Files/Play
@onready var character_file: CaseFile = $Stage/Files/Character
@onready var howto_file: CaseFile = $Stage/Files/HowTo
@onready var settings_file: CaseFile = $Stage/Files/Settings
@onready var quit_file: CaseFile = $Stage/Files/Quit
@onready var files: Array[CaseFile] = [play_file, character_file, howto_file, settings_file, quit_file]

static var _seen := false       # the full entrance plays once per run

var _intro: Tween
var _chosen := false            # something was picked, ignore everything else
var _form: NameForm
var _idle_left := 0.0
var _last_idle := -1

func _ready() -> void:
	var stand: ArtSprite = $Stage/Stand
	var stand_shadow := stand.as_shadow()
	stand_shadow.at = stand.at + Vector2(4, 6)
	stage.add_child(stand_shadow)
	stage.move_child(stand_shadow, stand.get_index())

	play_file.pressed.connect(_play)
	character_file.pressed.connect(func():
		GameState.character_return = "menu"
		_stamp(character_file, "character"))
	howto_file.pressed.connect(func(): _stamp(howto_file, "howto"))
	settings_file.pressed.connect(func(): _stamp(settings_file, "settings"))
	quit_file.pressed.connect(_quit)
	card.pressed.connect(_open_form)
	play_file.focus_entered.connect(func(): gavel.ready_up(true))
	play_file.focus_exited.connect(func(): gavel.ready_up(false))
	_link_focus()

	resized.connect(_layout)
	_layout()
	Desk.murmur(1.0)
	_enter()

# Everything sits on a 1152x648 stage, centred on the bottom edge. The
# background, bench and chains continue past it on other screen shapes.
func _layout() -> void:
	var u := MenuFeel.ART
	stage.position = Vector2(snappedf((size.x - stage.size.x) / 2.0, u), snappedf(size.y - stage.size.y, u))
	var origin := stage.position / u
	courtroom.fit(size / u, origin.x)
	# the bench tile repeats to both sides; starts left of the screen, in step with the stage
	var w := bench.texture.get_width()
	var left := origin.x - ceilf(origin.x / w + 1.0) * w
	bench.region_rect = Rect2(0, 0, ceilf(size.x / u) - left + w, bench.texture.get_height())
	bench.at = Vector2(left, origin.y + BENCH_TOP)
	under_bench.position = Vector2(-20, size.y - u)
	under_bench.size = Vector2(size.x + 40, 40)
	if _form:
		_form.fit(stage.position)

func _link_focus() -> void:
	for i in files.size():
		var f := files[i]
		f.focus_neighbor_top = f.get_path_to(files[i - 1])
		f.focus_neighbor_bottom = f.get_path_to(files[(i + 1) % files.size()])
		f.focus_neighbor_left = NodePath(".")
		f.focus_neighbor_right = f.get_path_to(card)
		f.focus_next = f.get_path_to(files[i + 1] if i + 1 < files.size() else card)
		f.focus_previous = f.get_path_to(files[i - 1] if i > 0 else card)
	card.focus_neighbor_left = card.get_path_to(settings_file)
	card.focus_neighbor_top = card.get_path_to(character_file)
	card.focus_neighbor_bottom = card.get_path_to(quit_file)
	card.focus_neighbor_right = NodePath(".")
	card.focus_next = card.get_path_to(play_file)
	card.focus_previous = card.get_path_to(quit_file)

func _set_active(on: bool) -> void:
	for f in files:
		f.active = on
	card.active = on

# --------------------------------------------------
# entrance
# --------------------------------------------------

func _enter() -> void:
	_intro = create_tween().set_parallel()
	if _seen:
		plaque.settle(8.0)
		for i in files.size():
			_fly_in(files[i], Vector2(-10 - 3 * i, 0), 0.0, MenuFeel.INTRO_SHORT)
		_fly_in(card, Vector2(0, 8), 0.0, MenuFeel.INTRO_SHORT)
		Desk.play("deal")
	else:
		_seen = true
		plaque.drop()
		for i in files.size():          # dealt from the bottom of the pile up
			var f := files[files.size() - 1 - i]
			var at := MenuFeel.INTRO_DEAL_START + i * MenuFeel.INTRO_DEAL_GAP
			_fly_in(f, Vector2(150, 230.0 - f.at.y), at, MenuFeel.INTRO_DEAL_TIME)
			_intro.tween_callback(Desk.play.bind("deal")).set_delay(at + MenuFeel.INTRO_DEAL_TIME * 0.75)
		_fly_in(card, Vector2(30, 100), MenuFeel.INTRO_CARD_AT, MenuFeel.INTRO_DEAL_TIME)
		gavel.sink(110)
		_intro.tween_method(gavel.sink, 110.0, 0.0, MenuFeel.INTRO_DEAL_TIME) \
			.set_delay(MenuFeel.INTRO_CARD_AT).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_intro.finished.connect(_settle)

func _fly_in(item: DeskItem, from: Vector2, delay: float, seconds: float) -> void:
	item.fly = from
	_intro.tween_property(item, "fly", Vector2.ZERO, seconds) \
		.set_delay(delay).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)

# the entrance is over, or was skipped
func _settle() -> void:
	if _intro == null:
		return
	if _intro.is_running():         # skipped
		_intro.kill()
		plaque.settle()
	_intro = null
	for f in files:
		f.fly = Vector2.ZERO
	card.fly = Vector2.ZERO
	gavel.sink(0)
	_idle_left = MenuFeel.IDLE_MIN
	_set_active(true)

func _input(event: InputEvent) -> void:
	if _intro and (event is InputEventMouseButton or event is InputEventKey or event is InputEventJoypadButton) \
			and event.is_pressed():
		get_viewport().set_input_as_handled()
		_settle()

# --------------------------------------------------
# keyboard: arrows and Enter work by themselves once something has focus
# --------------------------------------------------

func _unhandled_input(event: InputEvent) -> void:
	if _chosen or _intro or _form:
		return
	if event.is_action_pressed("ui_cancel"):
		# Esc reaches for Quit; a second Esc means it
		if quit_file.has_focus():
			_quit()
		else:
			quit_file.grab_focus()
	elif get_viewport().gui_get_focus_owner() == null:
		if event.is_action_pressed("ui_up"):
			quit_file.grab_focus()
		else:
			for a in ["ui_down", "ui_left", "ui_right", "ui_accept", "ui_focus_next"]:
				if event.is_action_pressed(a):
					play_file.grab_focus()
					break

# --------------------------------------------------
# choosing
# --------------------------------------------------

func _choose(file: CaseFile) -> bool:
	if _chosen:
		return false
	_chosen = true
	file.stay_out = true
	_set_active(false)
	return true

func _stamp(file: CaseFile, scene: String) -> void:
	if _choose(file):
		file.slam()
		_leave(scene)

func _play() -> void:
	if not _choose(play_file):
		return
	gavel.hit.connect(func():
		Desk.play("gavel")
		Desk.shake(MenuFeel.GAVEL_SHAKE)
		Desk.murmur(0.0, MenuFeel.MURMUR_HUSH)
		play_file.knock(MenuFeel.HIT_KNOCK))
	gavel.swing()
	_leave("play")

func _leave(scene: String) -> void:
	var tw := create_tween()
	tw.tween_interval(MenuFeel.LEAVE_AT)
	tw.tween_callback(func():
		# a Steam invite may already be taking the player somewhere else
		if not SceneRouter.is_leaving():
			SceneRouter.goto(scene))

func _quit() -> void:
	if not _choose(quit_file):
		return
	quit_file.slam()
	quit_file.hit.connect(func(): Desk.murmur(0.0, MenuFeel.QUIT_AT - MenuFeel.IMPACT_AT - 0.1))
	var tw := create_tween()
	tw.tween_interval(MenuFeel.QUIT_AT)
	tw.tween_callback(func():
		Desk.silence()
		get_tree().quit())

# --------------------------------------------------
# changing the name
# --------------------------------------------------

func _open_form() -> void:
	if _chosen or _form:
		return
	var by_keyboard := not card.is_hovered()
	_set_active(false)
	_form = NameForm.new()
	add_child(_form)
	_form.fit(stage.position)
	_form.closed.connect(func(new_name: String):
		_form = null
		_set_active(true)
		if by_keyboard:
			card.grab_focus()
		if new_name != "" and new_name != GameState.username:
			GameState.username = new_name
			GameState.save_profile()
			card.refresh()
			card.knock(MenuFeel.HIT_KNOCK)
			Desk.play("press"))

# --------------------------------------------------
# idle: now and then something small moves
# --------------------------------------------------

func _process(delta: float) -> void:
	if _intro or _chosen or _form:
		return
	_idle_left -= delta
	if _idle_left > 0.0:
		return
	_idle_left = randf_range(MenuFeel.IDLE_MIN, MenuFeel.IDLE_MAX)
	var things := [plaque.glint, plaque.twitch, play_file.curl, gavel.tap]
	var pick := randi() % things.size()
	if pick == _last_idle:
		pick = (pick + 1) % things.size()
	_last_idle = pick
	things[pick].call()
