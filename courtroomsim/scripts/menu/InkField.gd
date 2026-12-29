class_name InkField
extends LineEdit
## A line to write on: blue ink straight on the paper, no box. The ruled line
## under it turns blue while you write.

const PEN := IdCard.PEN
const HINT := Color8(142, 124, 104)
const HEIGHT := 15.0            # art px, the line included

var ruled := true               # false = the line is already printed on the paper

func _init(hint := "", longest := 0) -> void:
	placeholder_text = hint
	max_length = longest
	context_menu_enabled = false
	keep_editing_on_text_submit = true       # a refused entry can be fixed right away
	caret_blink = true
	secret_character = "*"
	for style in ["normal", "focus", "read_only"]:
		add_theme_stylebox_override(style, StyleBoxEmpty.new())
	add_theme_font_size_override("font_size", 30)
	add_theme_color_override("font_color", PEN)
	add_theme_color_override("font_uneditable_color", PEN)
	add_theme_color_override("font_selected_color", PEN)
	add_theme_color_override("font_placeholder_color", HINT)
	add_theme_color_override("caret_color", CaseFile.INK)
	add_theme_color_override("selection_color", Color(0.85, 0.68, 0.32, 0.55))
	add_theme_constant_override("caret_width", int(MenuFeel.ART))
	text_changed.connect(func(_t): Desk.play("type"))
	text_change_rejected.connect(func(_t): Desk.play("type", 0.7))
	focus_entered.connect(func(): _write.call_deferred())    # arrow keys reach it ready to write
	focus_entered.connect(queue_redraw)
	focus_exited.connect(queue_redraw)

## Puts it on a paper: `at` and `width` in art px.
func place(at: Vector2, width: float) -> InkField:
	position = at.round() * MenuFeel.ART
	size = Vector2(width, HEIGHT) * MenuFeel.ART
	return self

# edit() takes the focus, so two lines could pull it back and forth forever if
# the focus has moved on in the meantime
func _write() -> void:
	if has_focus() and not is_editing():
		edit()

# Up and Down leave the line (a LineEdit keeps them while writing)
func _gui_input(event: InputEvent) -> void:
	for dir in [["ui_up", SIDE_TOP], ["ui_down", SIDE_BOTTOM]]:
		if event.is_action_pressed(dir[0]):
			accept_event()
			var next := find_valid_focus_neighbor(dir[1])
			if next:
				next.grab_focus()

func _draw() -> void:
	if ruled:
		var u := MenuFeel.ART
		draw_rect(Rect2(0, size.y - u, size.x, u), PEN if has_focus() else CaseFile.INK)
		if has_focus():
			draw_rect(Rect2(0, size.y, size.x, u), PEN)
