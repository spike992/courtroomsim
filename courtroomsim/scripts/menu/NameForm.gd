class_name NameForm
extends Control
## "Change of name", a paper form laid over the bench. Enter signs it, Esc
## tears it up. Emits `closed` with the new name, or "" if nothing changed.

signal closed(new_name: String)

const MAX_LENGTH := 20
const PAPER_AT := Vector2(94, 44)        # in the 384x216 stage (art px)
const INK := CaseFile.INK

var _stage: Control                      # same place as the menu's stage
var _paper: ArtSprite
var _sheet: Control                      # everything that moves with the paper
var _shade: ColorRect
var _edit: LineEdit
var _done := false
var _tw: Tween

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP      # the bench below is out of reach
	_shade = ColorRect.new()
	_shade.color = Color(0.03, 0.015, 0.04, 0.55)
	_shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_shade)
	_stage = Control.new()
	_stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_stage)
	_sheet = Control.new()
	_sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stage.add_child(_sheet)

	_paper = ArtSprite.new("name_form")
	var shadow := _paper.as_shadow()
	shadow.at = Vector2(5, 7)
	_sheet.add_child(shadow)
	_sheet.add_child(_paper)
	_text("Change of Name", Vector2(0, 5), 60, INK).size.x = _paper.frame_size().x * MenuFeel.ART
	_text("Henceforth I shall be known as", Vector2(13, 30), 30, INK)
	_text("I am not hiding from anyone.", Vector2(26, 61), 30, INK)

	_edit = LineEdit.new()
	_edit.text = GameState.username
	_edit.max_length = MAX_LENGTH
	_edit.context_menu_enabled = false
	_edit.keep_editing_on_text_submit = true     # a refused name can be fixed right away
	_edit.caret_blink = true
	_edit.position = Vector2(21, 42) * MenuFeel.ART
	_edit.size = Vector2(158, 15) * MenuFeel.ART
	for style in ["normal", "focus", "read_only"]:
		_edit.add_theme_stylebox_override(style, StyleBoxEmpty.new())
	_edit.add_theme_font_size_override("font_size", 30)
	_edit.add_theme_color_override("font_color", IdCard.PEN)
	_edit.add_theme_color_override("font_selected_color", IdCard.PEN)
	_edit.add_theme_color_override("caret_color", INK)
	_edit.add_theme_color_override("selection_color", Color(0.85, 0.68, 0.32, 0.55))
	_edit.add_theme_constant_override("caret_width", int(MenuFeel.ART))
	_edit.text_changed.connect(func(_t): Desk.play("type"))
	_edit.text_change_rejected.connect(func(_t): Desk.play("type", 0.7))
	_edit.text_submitted.connect(func(_t): sign_it())
	_sheet.add_child(_edit)

	_button("Sign", Vector2(11, 84)).pressed.connect(sign_it)
	_button("Tear up", Vector2(94, 84)).pressed.connect(cancel)

	Desk.play("form_open")
	_slide(150.0, 0.0, MenuFeel.FORM_IN, Tween.TRANS_BACK, Tween.EASE_OUT)
	_shade.modulate.a = 0.0
	create_tween().tween_property(_shade, "modulate:a", 1.0, MenuFeel.FORM_IN * 0.6)
	_edit.grab_focus()
	_edit.select_all()

func fit(stage_at: Vector2) -> void:
	_stage.position = stage_at

func _text(text: String, at: Vector2, font_size: int, color: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.position = at * MenuFeel.ART
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", color)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER if font_size > 30 else HORIZONTAL_ALIGNMENT_LEFT
	_sheet.add_child(l)
	return l

func _button(text: String, at: Vector2) -> DeskItem:
	var b := DeskItem.new()
	b.art = "form_button"
	b.frames = 3
	b.state_frames = true
	b.slide = Vector2(0, -1)
	b.at = at
	_sheet.add_child(b)
	var l := b.write(text, Vector2(0, 6), 30, INK)
	l.size.x = b.size.x
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.active = true
	return b

# moves the paper from one height to another (art px below its place)
func _slide(from: float, to: float, seconds: float, trans: Tween.TransitionType, how: Tween.EaseType) -> void:
	if _tw:
		_tw.kill()
	var move := func(y: float): _sheet.position = (PAPER_AT + Vector2(0, y)).round() * MenuFeel.ART
	move.call(from)
	_tw = create_tween()
	_tw.tween_method(move, from, to, seconds).set_trans(trans).set_ease(how)

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		cancel()

func sign_it() -> void:
	var n := _edit.text.strip_edges()
	if n == "":
		_refuse()
	else:
		_close(n, -200.0)

func cancel() -> void:
	_close("", 200.0)

# nothing on the dotted line: the form shakes its head
func _refuse() -> void:
	if _done:
		return
	Desk.play("press", 0.8)
	_edit.edit()
	if _tw:
		_tw.kill()
	_tw = create_tween()
	for x in [-4, 4, -3, 2, 0]:
		_tw.tween_callback(func(): _sheet.position = (PAPER_AT + Vector2(x, 0)) * MenuFeel.ART)
		_tw.tween_interval(0.045)

func _close(new_name: String, towards: float) -> void:
	if _done:
		return
	_done = true
	_edit.release_focus()
	_edit.editable = false
	Desk.play("form_close")
	_slide(0.0, towards, MenuFeel.FORM_OUT, Tween.TRANS_QUAD, Tween.EASE_IN)
	_tw.parallel().tween_property(_shade, "modulate:a", 0.0, MenuFeel.FORM_OUT)
	_tw.tween_callback(func():
		closed.emit(new_name)
		queue_free())
