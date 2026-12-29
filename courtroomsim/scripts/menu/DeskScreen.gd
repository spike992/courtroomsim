class_name DeskScreen
extends Control
## Base of every screen that takes place on the judge's bench: main menu, Play,
## Character, How to Play, Settings, lobby, role reveal. Courtroom and bench are
## the same picture in all of them; only the things on the desk slide out and in,
## so the camera seems to never leave the desk.
##
## A screen inherits scenes/DeskScreen.tscn, extends this script, registers what
## lies on its desk with put(), and leaves with leave_to(). The Back nameplate
## and Esc both call go_back().

const BENCH_TOP := 160          # art px from the top of the stage
const NAV_KEYS := ["ui_down", "ui_up", "ui_left", "ui_right", "ui_accept", "ui_focus_next", "ui_focus_prev"]
const DESK := ["menu", "play", "character", "howto", "settings", "lobby", "role_reveal"]   # SceneRouter names

static var _last := ""          # the desk screen that has just made way for this one

@export var screen := ""        # this screen's SceneRouter name

@onready var courtroom: Courtroom = $Courtroom
@onready var bench: ArtSprite = $Bench
@onready var under_bench: ColorRect = $UnderBench
@onready var stage: Control = $Stage
@onready var front: Control = $Front
@onready var back: DeskItem = $Front/Back

var came_from := ""             # desk screen shown before, "" if it was something else
var leaving := false

var _things: Array[Dictionary] = []     # {node, off, home, stays}
var _moving: Tween

func _ready() -> void:
	came_from = _last
	_last = ""
	back.write("Back", Vector2(24, 0), 60, CaseFile.INK)
	back.pressed.connect(go_back)
	resized.connect(_layout)
	_layout()

# Everything sits on a 1152x648 stage, centred on the bottom edge. The
# background and bench continue past it on other screen shapes.
func _layout() -> void:
	var u := MenuFeel.ART
	stage.position = Vector2(snappedf((size.x - stage.size.x) / 2.0, u), snappedf(size.y - stage.size.y, u))
	front.position = stage.position
	var origin := stage.position / u
	courtroom.fit(size / u, origin.x)
	# the bench tile repeats to both sides; starts left of the screen, in step with the stage
	var w := bench.texture.get_width()
	var left := origin.x - ceilf(origin.x / w + 1.0) * w
	bench.region_rect = Rect2(0, 0, ceilf(size.x / u) - left + w, bench.texture.get_height())
	bench.at = Vector2(left, origin.y + BENCH_TOP)
	under_bench.position = Vector2(-20, size.y - u)
	under_bench.size = Vector2(size.x + 40, 40)

# --------------------------------------------------
# things on the desk
# --------------------------------------------------

## Something that lies on the desk. It comes from `off` (art px from its place)
## and leaves the same way, unless the screen before or after is in `stays`:
## that one has the same thing in the same place.
func put(node: Node, off: Vector2, stays: Array = []) -> void:
	_things.append({"node": node, "off": off, "home": node.position, "stays": stays})

func _shift(thing: Dictionary, off: Vector2) -> void:
	var node: Node = thing.node
	if node is DeskItem or node is PaperSheet:
		node.fly = off
	else:
		node.position = thing.home + off.round() * MenuFeel.ART

## `off` stretched until it's really off the screen: wide and tall windows show
## more than the stage to the left, right and top.
func far(off: Vector2) -> Vector2:
	var margin := stage.position / MenuFeel.ART
	return off + Vector2(signf(off.x) * margin.x, minf(signf(off.y), 0.0) * margin.y)

# only what isn't on both screens moves
func _movers(other: String) -> Array[Dictionary]:
	return _things.filter(func(t): return is_instance_valid(t.node) and not other in t.stays)

## Slides everything onto the desk. Call it at the end of _ready().
func arrive() -> void:
	var movers := _movers(came_from)
	if came_from == "" or came_from == "menu":
		movers.append({"node": back, "off": Vector2(0, 40), "home": back.position, "stays": []})
	_moving = create_tween().set_parallel()
	for i in movers.size():
		var t: Dictionary = movers[i]
		var off := far(t.off)
		_shift(t, off)
		_moving.tween_method(func(k: float): _shift(t, off * k), 1.0, 0.0, MenuFeel.SCREEN_IN) \
			.set_delay(i * MenuFeel.SCREEN_GAP).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	Desk.play("deal")
	set_items_active(true)

## Clears the desk and goes to another screen.
func leave_to(scene: String) -> void:
	if leaving:
		return
	leaving = true
	set_items_active(false)
	if not scene in DESK:
		_go(scene, 0.25)
		return
	if _moving:
		_moving.kill()
	var movers := _movers(scene)
	if scene in ["menu", "role_reveal"]:         # they have no Back plate
		movers.append({"node": back, "off": Vector2(0, 40), "home": back.position, "stays": []})
	_moving = create_tween().set_parallel()
	for t in movers:
		var off := far(t.off)
		_moving.tween_method(func(k: float): _shift(t, off * k), 0.0, 1.0, MenuFeel.SCREEN_OUT) \
			.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	Desk.play("form_close")
	_moving.chain().tween_callback(func():
		if not SceneRouter.is_leaving():
			_last = screen
		_go(scene, 0.0))

func _go(scene: String, fade: float) -> void:
	# a Steam invite may already be taking the player somewhere else
	if not SceneRouter.is_leaving():
		SceneRouter.goto(scene, fade)

# --------------------------------------------------
# for the screens to fill in
# --------------------------------------------------

## Back was clicked or Esc pressed.
func go_back() -> void:
	leave_to("menu")

## Switch everything clickable on or off.
func set_items_active(on: bool) -> void:
	back.active = on

## What the keyboard picks first when nothing has the focus.
func first_item() -> Control:
	return back

# --------------------------------------------------
# keyboard
# --------------------------------------------------

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		if not leaving:
			Desk.play("press")
			back.knock(MenuFeel.HIT_KNOCK)
			go_back()
	elif leaving:
		if event is InputEventKey or event is InputEventMouseButton:
			get_viewport().set_input_as_handled()
	elif wakes_keyboard(event):
		get_viewport().set_input_as_handled()
		first_item().grab_focus()

## True for the first arrow, Tab or Enter while nothing has the focus. From then
## on those keys work by themselves. This has to happen in _input: a moment later
## Godot would pick any item it likes.
func wakes_keyboard(event: InputEvent) -> bool:
	return get_viewport().gui_get_focus_owner() == null and NAV_KEYS.any(func(a): return event.is_action_pressed(a))

## Arrow keys and Tab go through `items` from top to bottom and around.
static func chain(items: Array) -> void:
	var n := items.size()
	for i in n:
		var c: Control = items[i]
		var up: Control = items[(i - 1 + n) % n]
		var down: Control = items[(i + 1) % n]
		c.focus_neighbor_top = c.get_path_to(up)
		c.focus_neighbor_bottom = c.get_path_to(down)
		c.focus_previous = c.get_path_to(up)
		c.focus_next = c.get_path_to(down)
