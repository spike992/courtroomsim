class_name WeightSlider
extends HSlider
## A brass weight on a balance beam, 0 to 100: one art pixel per percent, a click
## on every tenth. `let_go` fires when the mouse releases it, or when the arrow
## keys have rested for a moment.

signal let_go

const WEIGHT_W := 17.0          # slider_weight.png; its middle is on the 0 notch when it's at the far left
const BEAM_Y := 4.0             # the beam below the top of the weight

var _weight: ArtSprite
var _held := false
var _tenth := 0
var _rest := 0.0                # > 0: keys were used, waiting for them to rest

## `at` = top left of the beam's picture on the paper, art px.
func place(at: Vector2) -> WeightSlider:
	# the engine keeps the middle of its grabber half a grabber away from both ends
	position = (at - Vector2(0, BEAM_Y)) * MenuFeel.ART
	size = Vector2(100 + WEIGHT_W, 22) * MenuFeel.ART
	return self

func _init() -> void:
	min_value = 0
	max_value = 100
	step = 1
	for s in ["slider", "grabber_area", "grabber_area_highlight"]:
		add_theme_stylebox_override(s, StyleBoxEmpty.new())
	# invisible, but its width decides which value a click means
	var blank := ImageTexture.create_from_image(Image.create_empty(int(WEIGHT_W * MenuFeel.ART), 3, false, Image.FORMAT_RGBA8))
	for i in ["grabber", "grabber_highlight", "grabber_disabled"]:
		add_theme_icon_override(i, blank)
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND

func _ready() -> void:
	var beam := ArtSprite.new("slider_beam")
	beam.at = Vector2(0, BEAM_Y)
	add_child(beam)
	_weight = ArtSprite.new("slider_weight", 3)
	add_child(_weight)
	_tenth = int(value / 10.0)
	value_changed.connect(_moved)
	drag_started.connect(func():
		_held = true
		Desk.play("press"))
	drag_ended.connect(func(_changed):
		_held = false
		let_go.emit())
	mouse_entered.connect(func():
		if not get_viewport().gui_get_focus_owner() is LineEdit:
			grab_focus())
	mouse_exited.connect(func():
		if not _held: release_focus())
	focus_entered.connect(func(): Desk.play("hover"))
	_place()

func _moved(v: float) -> void:
	if int(v / 10.0) != _tenth:
		_tenth = int(v / 10.0)
		Desk.play("notch", 0.9 + v / 500.0)
	_place()

func _place() -> void:
	_weight.at = Vector2(value, 0)

func _gui_input(event: InputEvent) -> void:
	for dir in [["ui_left", -1.0], ["ui_right", 1.0]]:
		if event.is_action_pressed(dir[0], true):
			value += dir[1] * MenuFeel.SLIDER_KEY_STEP
			_rest = MenuFeel.SAMPLE_AFTER_KEY
			accept_event()

func _process(delta: float) -> void:
	_weight.frame = 2 if _held else (1 if has_focus() else 0)
	if _rest > 0.0:
		_rest -= delta
		if _rest <= 0.0:
			let_go.emit()
