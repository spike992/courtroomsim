class_name CaseList
extends PaperSheet
## The host's list of cases: a random one first, then every title. Clicking one
## circles it, tells the lobby and puts the list away.

signal picked(case_id: String)
signal closed

const LEFT := 13.0
const TOP := 31.0
const ROW := 18.0
const SHOWN := 6
const RANDOM := "Any case: surprise us"

var rows: Array[CaseRow] = []
var close_btn: TagButton
var open := false

var _scroll: ScrollContainer
var _list: Control
var _off := Vector2.ZERO                  # where it comes from and goes to

class CaseRow extends DeskItem:
	var case_id := ""
	var chosen := false
	var words := ""

	func _init(id: String, title: String, i: int) -> void:
		super()
		case_id = id
		words = title
		art = "case_row"
		frames = 3
		flat = true
		slide = Vector2.ZERO
		at = Vector2(0, i * ROW)

	func _ready() -> void:
		super()
		var l := write(words, Vector2(5, 4), 30, CaseFile.INK)
		l.size.x = 171 * MenuFeel.ART
		l.clip_text = true
		l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS

	func _pose() -> void:
		super()
		body.frame = 2 if chosen else (1 if is_out() else 0)

func _init(spot := Vector2.ZERO) -> void:
	super("docket_sheet", spot)

func _ready() -> void:
	super()
	write("Pick a Case", Vector2(LEFT, 5), 60)
	_scroll = ScrollContainer.new()
	_scroll.position = Vector2(LEFT - 1, TOP) * MenuFeel.ART
	_scroll.size = Vector2(178, ROW * SHOWN) * MenuFeel.ART
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.follow_focus = true
	PaperSheet.ink_bar(_scroll.get_v_scroll_bar(), ROW)
	add_child(_scroll)
	_list = Control.new()
	_list.mouse_filter = Control.MOUSE_FILTER_PASS
	_scroll.add_child(_list)
	close_btn = TagButton.new("Never mind", Vector2(LEFT, 153))
	add_child(close_btn)
	close_btn.pressed.connect(put_away)
	visible = false

func bring(cases: Array, selected: String, from: Vector2) -> void:
	for r in rows:
		r.queue_free()
	rows.clear()
	var all := [{"case_id": "", "title": RANDOM}] + cases
	for i in all.size():
		var r := CaseRow.new(str(all[i].get("case_id", "")), str(all[i].get("title", "")), i)
		r.chosen = r.case_id == selected
		_list.add_child(r)
		r.active = true
		r.pressed.connect(_pick.bind(r))
		rows.append(r)
	_list.custom_minimum_size = Vector2(170, ROW * all.size()) * MenuFeel.ART
	close_btn.enable(true)
	DeskScreen.chain(rows + [close_btn])
	_off = from
	open = true
	visible = true
	slide(from, Vector2.ZERO, MenuFeel.SCREEN_IN)
	Desk.play("form_open")
	first_row().grab_focus()

## The case that is chosen now.
func first_row() -> CaseRow:
	for r in rows:
		if r.chosen:
			return r
	return rows[0]

func _pick(row: CaseRow) -> void:
	if not open:
		return
	for r in rows:
		r.chosen = r == row
	Desk.play("pen")
	picked.emit(row.case_id)
	_leave(MenuFeel.PICK_HOLD)

func put_away() -> void:
	if open:
		_leave(0.0)

func _leave(wait: float) -> void:
	open = false
	close_btn.enable(false)
	for r in rows:
		r.active = false
	closed.emit()
	var tw := create_tween()
	tw.tween_interval(maxf(wait, 0.001))
	tw.tween_callback(func():
		if open:
			return
		Desk.play("form_close")
		slide(Vector2.ZERO, _off, MenuFeel.SCREEN_OUT, Tween.EASE_IN).tween_callback(func(): visible = open))
