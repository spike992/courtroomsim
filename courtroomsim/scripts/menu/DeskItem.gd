class_name DeskItem
extends TextureButton
## A thing on the bench you can pick: it slides on hover (or keyboard focus),
## sinks the moment the mouse goes down, and casts a shadow that grows as it
## lifts. The button's own rectangle is only the hit area and never moves, so
## the item can't slide out from under the mouse.
##
## `pressed` fires on release inside, as usual.

@export var art := ""                         # assets/menu/<art>.png
@export var frames := 1
@export var state_frames := false             # frames are: normal, hovered, pressed
@export var at := Vector2.ZERO                # top left of the art in the parent (art px)
@export var slide := Vector2(MenuFeel.HOVER_SLIDE, 0)  # where it goes when hovered (art px)
@export var grip := Rect2(0, 0, 0, 0)         # clickable part of the art (art px); empty = all of it
@export var flat := false                     # printed on something: no shadow, no sinking

var body: ArtSprite                           # the art; add extras (labels) to `skin`
var skin: Node2D                              # moves with the art
var fly := Vector2.ZERO                       # entrance offset (art px)
var stay_out := false                         # keep it slid out, whatever the mouse does
var active := false:                          # false = ignores mouse and keyboard
	set(v):
		active = v
		focus_mode = Control.FOCUS_ALL if v else Control.FOCUS_NONE
		if v and is_hovered():                # the mouse was already waiting there
			grab_focus()

var _shadow: ArtSprite
var _out := 0.0                               # 0 = at rest, 1 = slid out (springs past 1)
var _out_speed := 0.0
var _sink := 0.0                              # 1 = pushed down
var _sink_speed := 0.0

func _init() -> void:
	focus_mode = Control.FOCUS_NONE
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND

func _ready() -> void:
	skin = Node2D.new()
	body = ArtSprite.new(art, frames)
	_shadow = body.as_shadow()
	_shadow.visible = not flat
	add_child(_shadow)
	add_child(skin)
	skin.add_child(body)
	if grip.size == Vector2.ZERO:
		grip = Rect2(Vector2.ZERO, body.frame_size())
	size = grip.size * MenuFeel.ART
	position = (at + grip.position).round() * MenuFeel.ART
	mouse_entered.connect(func():
		if active and _typing():              # don't pull the pen out of the player's hand
			Desk.play("hover")
		elif active:
			grab_focus())
	mouse_exited.connect(func():
		if active and has_focus(): release_focus())
	focus_entered.connect(func(): Desk.play("hover"))
	button_down.connect(func():
		if active:
			Desk.play("press")
			_sink = 1.0
			_sink_speed = 0.0
			_pose())
	_pose()

func is_out() -> bool:
	return has_focus() or stay_out or (active and is_hovered() and _typing())

# a text field has the keyboard right now
func _typing() -> bool:
	return is_inside_tree() and get_viewport().gui_get_focus_owner() is LineEdit

# once it has slid out, the part sticking out counts too
func _has_point(point: Vector2) -> bool:
	var area := Rect2(Vector2.ZERO, size)
	if is_out():
		area = area.merge(Rect2(slide * MenuFeel.ART, size))
	return area.has_point(point)

# the mouse takes over again after the keyboard moved the focus away
func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and active and not has_focus() and event.button_mask == 0 and not _typing():
		grab_focus()

## Knock it down hard (something just hit it); it springs back by itself.
func knock(depth: float) -> void:
	_sink = depth / MenuFeel.PRESS_DEPTH
	_sink_speed = 0.0
	_pose()

func _process(delta: float) -> void:
	var held := get_draw_mode() in [DRAW_PRESSED, DRAW_HOVER_PRESSED]
	# small steps, so a slow frame can't make the springs explode
	var steps := clampi(ceili(delta / 0.004), 1, 25)
	var dt := minf(delta, 0.1) / steps
	var w := TAU * MenuFeel.HOVER_SPEED
	for i in steps:
		_out_speed += (w * w * (float(is_out()) - _out) - 2.0 * MenuFeel.HOVER_BOUNCE * w * _out_speed) * dt
		_out += _out_speed * dt
		if held and active:
			_sink = 1.0
			_sink_speed = 0.0
		else:
			_sink_speed += (w * w * 4.0 * (0.0 - _sink) - 2.0 * 0.6 * w * 2.0 * _sink_speed) * dt
			_sink += _sink_speed * dt
	_pose()

func _pose() -> void:
	if state_frames:
		body.frame = 2 if _sink > 0.5 else (1 if is_out() else 0)
	var spot := -grip.position + slide * _out + Vector2(0, 0.0 if flat else MenuFeel.PRESS_DEPTH * _sink) + fly
	skin.position = spot.round() * MenuFeel.ART
	var lift := clampf(_out + fly.length() / 60.0, 0.0, 1.4) * (1.0 - clampf(_sink, 0.0, 1.0))
	var gap := MenuFeel.SHADOW_REST.lerp(MenuFeel.SHADOW_LIFT, lift)
	_shadow.at = spot.round() + gap * (1.0 - 0.6 * clampf(_sink, 0.0, 1.0))
	_shadow.frame = body.frame

## Text typed on the item, in the game font. size 30 = one art pixel per font pixel.
func write(text: String, spot: Vector2, font_size: int, color: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.position = spot * MenuFeel.ART
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", color)
	skin.add_child(l)
	return l
