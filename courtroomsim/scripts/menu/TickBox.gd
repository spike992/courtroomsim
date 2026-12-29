class_name TickBox
extends DeskItem
## A printed square with a line of text; clicking ticks it with a pen.
## Use button_pressed and `toggled` as with any check box.

var _label: Label
var _words := ""

func _init(words := "", spot := Vector2.ZERO) -> void:
	super()
	_words = words
	art = "checkbox"
	frames = 2
	flat = true
	toggle_mode = true
	at = spot
	slide = Vector2(1, 0)

func _ready() -> void:
	var width := ThemeDB.get_project_theme().default_font.get_string_size(_words, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
	grip = Rect2(0, 0, 22 + ceilf(width / MenuFeel.ART), 16)     # the words count as well
	super()
	_label = write(_words, Vector2(21, 3), 30, CaseFile.INK)
	focus_entered.connect(_look)
	focus_exited.connect(_look)
	toggled.connect(func(_on):
		Desk.play("pen")
		_look())
	_look()

func _look() -> void:
	body.frame = int(button_pressed)
	_label.add_theme_color_override("font_color", IdCard.PEN if has_focus() else CaseFile.INK)

## Sets the tick without a sound or a signal.
func tick(on: bool) -> void:
	set_pressed_no_signal(on)
	if _label:
		_look()
