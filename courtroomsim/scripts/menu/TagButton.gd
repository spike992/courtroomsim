class_name TagButton
extends DeskItem
## A card button with a word on it: the big one that finishes a form, or the
## small one next to a line.

@export var text := ""
@export var small := false

var usable := true:                 # false = greyed out
	set(v):
		usable = v
		_refresh()

var _label: Label
var _wanted := false                # active, as far as the screen is concerned

func _init(label := "", spot := Vector2.ZERO, is_small := false) -> void:
	super()
	text = label
	at = spot
	small = is_small
	frames = 3
	state_frames = true
	slide = Vector2(0, -1)

func _ready() -> void:
	art = "small_tag" if small else "form_button"
	super()
	_label = write(text, Vector2(0, 4 if small else 6), 30, CaseFile.INK)
	_label.size.x = size.x
	_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_refresh()

func set_text(label: String) -> void:
	text = label
	if _label:
		_label.text = label

## Use this instead of `active`, so a greyed out button stays off.
func enable(on: bool) -> void:
	_wanted = on
	_refresh()

func _refresh() -> void:
	active = _wanted and usable
	disabled = not usable
	if _label:
		body.modulate = Color.WHITE if usable else Color(0.88, 0.86, 0.84)
		_label.modulate.a = 1.0 if usable else 0.42
