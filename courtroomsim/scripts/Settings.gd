extends DeskScreen
## Settings: a form with a brass weight per volume, a box to tick for fullscreen
## and, on a slip under the form ("Advanced"), the server URL override.

const FORM_AT := Vector2(84, 4)
const SLIP_AT := Vector2(97, 149)         # when it's pulled out
const SLIP_IN := Vector2(0, -46)          # tucked under the form
const ROWS := [37.0, 57.0, 77.0]

var form: PaperSheet
var slip: PaperSheet
var sliders: Array[WeightSlider] = []
var fullscreen_check: TickBox
var url_input: InkField
var save_btn: TagButton
var advanced_btn: TagButton
var status: Label
var _advanced := false

func _ready() -> void:
	super()
	slip = PaperSheet.new("settings_slip", SLIP_AT)
	stage.add_child(slip)
	slip.write("Server URL", Vector2(10, 5))
	slip.write("empty = default", Vector2(118, 5), 30, InkField.HINT)
	url_input = InkField.new("default").place(Vector2(10, 14), 186)
	url_input.text = AppConfig.server_url
	url_input.text_submitted.connect(func(_t): _on_save())
	slip.add_child(url_input)
	slip.write("Used the next time you connect.", Vector2(10, 30))
	slip.visible = false

	form = PaperSheet.new("settings_sheet", FORM_AT)
	stage.add_child(form)
	form.write("Settings", Vector2(21, 5), 60)
	_volume(0, "Master", AppConfig.master, func(v): AppConfig.master = v)
	_volume(1, "Music", AppConfig.music, func(v): AppConfig.music = v)
	var effects := _volume(2, "Effects", AppConfig.sfx, func(v): AppConfig.sfx = v)
	effects.let_go.connect(func(): Desk.play("stamp"))        # this loud

	fullscreen_check = TickBox.new("Fullscreen", Vector2(13, 97))
	form.add_child(fullscreen_check)
	fullscreen_check.tick(AppConfig.fullscreen)
	fullscreen_check.toggled.connect(func(on):
		AppConfig.fullscreen = on
		AppConfig.apply_fullscreen())

	save_btn = TagButton.new("Save", Vector2(12, 118))
	advanced_btn = TagButton.new("Advanced", Vector2(94, 120), true)
	form.add_child(save_btn)
	form.add_child(advanced_btn)
	save_btn.pressed.connect(_on_save)
	advanced_btn.pressed.connect(_toggle_advanced)
	status = form.write("", Vector2(156, 125), 30, IdCard.PEN)

	_link()
	put(form, Vector2(310, 0))
	put(slip, Vector2(310, 0))
	arrive()

func _volume(row: int, title: String, value: float, apply: Callable) -> WeightSlider:
	var y: float = ROWS[row]
	form.write(title, Vector2(14, y))
	var s := WeightSlider.new().place(Vector2(66, y - 3))
	s.value = roundf(value * 100.0)
	form.add_child(s)
	var percent := form.write("%d%%" % int(s.value), Vector2(188, y))
	percent.size.x = 30 * MenuFeel.ART
	percent.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	s.value_changed.connect(func(v):
		percent.text = "%d%%" % int(v)
		apply.call(v / 100.0)
		AppConfig.apply_audio())
	sliders.append(s)
	return s

func _toggle_advanced() -> void:
	_advanced = not _advanced
	advanced_btn.set_text("Tuck in" if _advanced else "Advanced")
	Desk.play("form_open" if _advanced else "form_close")
	if _advanced:
		slip.visible = true
		slip.slide(SLIP_IN, Vector2.ZERO, MenuFeel.SLIP_TIME)
		url_input.grab_focus()
	else:
		url_input.release_focus()
		slip.slide(slip.fly, SLIP_IN, MenuFeel.SLIP_TIME).tween_callback(func(): slip.visible = false)
	_link()

func _persist() -> void:
	AppConfig.server_url = url_input.text.strip_edges()
	AppConfig.save_settings()

func _on_save() -> void:
	if leaving:
		return
	_persist()
	form.stamp("ink_filed", Vector2(166, 91), func(): status.text = "Saved.")

func go_back() -> void:
	if not leaving:
		_persist()
	super()

func set_items_active(on: bool) -> void:
	super(on)
	for s in sliders:
		s.editable = on
		s.focus_mode = Control.FOCUS_ALL if on else Control.FOCUS_NONE
	fullscreen_check.active = on
	save_btn.enable(on)
	advanced_btn.enable(on)
	url_input.editable = on

func first_item() -> Control:
	return sliders[0]

func _link() -> void:
	var items: Array = []
	items.append_array(sliders)
	items.append_array([fullscreen_check, save_btn, advanced_btn])
	if _advanced:
		items.append(url_input)
	items.append(back)
	chain(items)
	save_btn.focus_neighbor_right = save_btn.get_path_to(advanced_btn)
	advanced_btn.focus_neighbor_left = advanced_btn.get_path_to(save_btn)
