extends DeskScreen
## Play: the court docket. Three files to choose from (open a case, join by
## code, public docket); the chosen one puts its sheet on the bench. Without a
## server, every sheet makes way for a CLOSED sign until it answers again.

const SHEET_AT := Vector2(184, 6)
const SHEET_OFF := Vector2(210, 0)
const LEFT := 13.0                  # where text starts on the sheet, art px
const LINE := 170.0                 # how long a line is
const LIST_Y := 30.0
const ROW := 26.0
const ROWS_SHOWN := 4
const SAY_Y := 138.0                # the one line of news, same place on every sheet
const BUTTON_Y := 153.0

const ERR_TEXT := {
	"ROOM_NOT_FOUND": "No room with that code.",
	"WRONG_PASSWORD": "Wrong password.",
	"ROOM_FULL": "All three seats are taken.",
	"ROOM_IN_GAME": "That trial has already started.",
	"USERNAME_ALREADY_EXISTS": "Someone in there has your name.",
	"MISSING_ROOM_OR_USERNAME": "Missing room or name.",
	"MISSING_USERNAME": "Set a name first, on the menu.",
	"NAME_TOO_LONG": "Your name is over 20 characters.",
}
const ERR_INK := {
	"ROOM_NOT_FOUND": "ink_lost",
	"WRONG_PASSWORD": "ink_denied",
	"ROOM_FULL": "ink_full",
	"ROOM_IN_GAME": "ink_session",
}

@onready var card: IdCard = $Stage/IdCard
@onready var files := {
	"open": $Stage/Files/Open as CaseFile,
	"code": $Stage/Files/Code as CaseFile,
	"docket": $Stage/Files/Docket as CaseFile,
}

var sheet: PaperSheet
var under: PaperSheet               # the blank sheet below, seen while a new one is laid down
var pages := {}                     # name -> Control with everything on that sheet
var say := {}                       # name -> Label for news

var name_input: InkField
var pw_input: InkField
var public_tick: TickBox
var create_btn: TagButton
var id_input: InkField
var paste_btn: TagButton
var join_pw_input: InkField
var join_id_btn: TagButton
var scroll: ScrollContainer
var room_list: Control
var sel_pw: InkField
var join_sel_btn: TagButton
var refresh_btn: TagButton
var empty: Control
var open_one_btn: TagButton
var retry_btn: TagButton

var _page := ""                     # the chosen file, "" at first
var _shown := ""                    # the sheet on the bench: a page, or "closed"
var _rooms: Array = []
var _rows: Array[DocketRow] = []
var _selected_id := ""
var _join_pw := ""                  # password we sent; kept for Steam invites once we're in
var _listed := false                # the server has answered at least once
var _deal_rows := false             # the next list slides in row by row
var _waiting := 0.0                 # > 0: the server owes us an answer
var _knocking := 0.0                # > 0: trying to reach the server
var _next_look := 0.0               # seconds until the docket is read again
var _joined := false
var _grace := 1.5                   # seconds a slow first connection gets before the CLOSED sign

func _ready() -> void:
	super()
	card.focus_mode = Control.FOCUS_NONE
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	put($Stage/Stand, Vector2(-190, 0), ["menu"])
	put(card, Vector2(0, 100), ["menu"])
	for n in files:
		put(files[n], Vector2(-190, 0))
		files[n].pressed.connect(choose.bind(n))
	_build()

	NetworkManager.message_received.connect(_on_message)
	if came_from == "menu":
		Desk.murmur(MenuFeel.MURMUR_SCENES[scene_file_path], 3.0)    # the gavel had silenced it
	arrive()
	put(sheet, SHEET_OFF)                # these come when a file is chosen, but leave with the rest
	put(under, SHEET_OFF)
	_show_sheet()
	_refresh()

	# a Steam invite brought us here: join that room through the normal Join by Code flow
	var invite: Dictionary = SteamManager.take_pending_join()
	if not invite.is_empty():
		choose("code")
		id_input.text = str(invite.get("room", ""))
		join_pw_input.text = str(invite.get("password", ""))
		_on_join_id()

# --------------------------------------------------
# the sheets
# --------------------------------------------------

func _build() -> void:
	under = PaperSheet.new("docket_sheet", SHEET_AT + Vector2(1, 2))
	sheet = PaperSheet.new("docket_sheet", SHEET_AT)
	stage.add_child(under)
	stage.add_child(sheet)
	under.visible = false
	sheet.visible = false
	for n in ["open", "code", "docket", "closed"]:
		var p := Control.new()
		p.size = sheet.size
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p.visible = false
		sheet.add_child(p)
		pages[n] = p
		say[n] = _write(n, "", SAY_Y)
	_build_open()
	_build_code()
	_build_docket()
	_build_closed()

func _write(page: String, text: String, y: float, font_size := 30, color := CaseFile.INK) -> Label:
	return sheet.write(text, Vector2(LEFT, y), font_size, color, pages[page])

func _button(page: String, text: String, spot: Vector2, small: bool, action: Callable) -> TagButton:
	var b := TagButton.new(text, spot, small)
	pages[page].add_child(b)
	b.pressed.connect(action)
	return b

func _field(page: String, hint: String, y: float, longest: int, submit: Callable, secret := false) -> InkField:
	var f := InkField.new(hint, longest).place(Vector2(LEFT, y), LINE)
	f.secret = secret
	pages[page].add_child(f)
	f.text_submitted.connect(func(_t): submit.call())
	f.text_changed.connect(func(_t): _clear_news())
	return f

func _build_open() -> void:
	_write("open", "Open a Case", 5, 60)
	_write("open", "Name of the case", 32)
	name_input = _field("open", "The Case of the...", 42, 40, _on_create)
	_write("open", "Password, if any", 65)
	pw_input = _field("open", "none", 75, 40, _on_create, true)
	public_tick = TickBox.new("List it on the docket", Vector2(LEFT, 99))
	pages.open.add_child(public_tick)
	public_tick.tick(true)
	var by := _write("open", "Filed by " + GameState.username, 119, 30, IdCard.PEN)
	by.clip_text = true
	by.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	by.size.x = LINE * MenuFeel.ART
	create_btn = _button("open", "Open", Vector2(LEFT, BUTTON_Y), false, _on_create)

func _build_code() -> void:
	_write("code", "Join by Code", 5, 60)
	_write("code", "Room code", 36)
	paste_btn = _button("code", "Paste", Vector2(LEFT + LINE - 55, 31), true, _on_paste)
	id_input = _field("code", "%d letters" % GameState.CODE_LENGTH, 46, GameState.CODE_LENGTH, _on_join_id)
	id_input.add_theme_font_size_override("font_size", 60)
	id_input.size = Vector2(110, 23) * MenuFeel.ART
	id_input.text_changed.connect(_on_code_typed)
	id_input.gui_input.connect(func(e: InputEvent):       # Ctrl+V does what Paste does
		if e.is_action_pressed("ui_paste"):
			id_input.accept_event()
			_on_paste())
	_write("code", "Password, if any", 75)
	join_pw_input = _field("code", "none", 85, 40, _on_join_id, true)
	_write("code", "The host finds it at the top\nof their lobby.", 108, 30, InkField.HINT).add_theme_constant_override("line_spacing", 0)
	join_id_btn = _button("code", "Join", Vector2(LEFT, BUTTON_Y), false, _on_join_id)

func _build_docket() -> void:
	_write("docket", "Public Docket", 5, 60)
	scroll = ScrollContainer.new()
	scroll.position = Vector2(LEFT - 1, LIST_Y) * MenuFeel.ART
	scroll.size = Vector2(LINE + 8, ROW * ROWS_SHOWN) * MenuFeel.ART
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	PaperSheet.ink_bar(scroll.get_v_scroll_bar(), ROW)
	scroll.get_v_scroll_bar().value_changed.connect(func(_v): _clear_ink())      # the ink would stay behind
	pages.docket.add_child(scroll)
	room_list = Control.new()
	room_list.mouse_filter = Control.MOUSE_FILTER_PASS
	scroll.add_child(room_list)
	sel_pw = _field("docket", "", SAY_Y - 3, 40, _on_join_selected, true)
	join_sel_btn = _button("docket", "Join", Vector2(LEFT, BUTTON_Y), false, _on_join_selected)
	refresh_btn = _button("docket", "Refresh", Vector2(LEFT + LINE - 55, BUTTON_Y + 2), true, _on_refresh)

	empty = Control.new()
	empty.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pages.docket.add_child(empty)
	var spider := ArtSprite.new("docket_empty")
	spider.at = Vector2(66, 28)
	empty.add_child(spider)
	_centred(sheet.write("The docket is empty.", Vector2(0, 100), 30, CaseFile.INK, empty))
	_centred(sheet.write("Somebody has to go first.", Vector2(0, 112), 30, CaseFile.INK, empty))
	open_one_btn = _button("docket", "Open one", Vector2(LEFT, BUTTON_Y), false, choose.bind("open"))
	_show_rooms()

func _build_closed() -> void:
	_write("closed", "Court Closed", 5, 60)
	var sign_board := ArtSprite.new("docket_closed")
	sign_board.at = Vector2(40, 32)
	pages.closed.add_child(sign_board)
	_write("closed", "The server doesn't answer.", 107)
	_write("closed", "It may be out for lunch.", 119)
	# not where Open and Join are: the form can come back just as you click
	retry_btn = _button("closed", "Knock", Vector2(LEFT + LINE - 78, BUTTON_Y), false, _on_retry)

func _centred(l: Label) -> void:
	l.size.x = sheet.size.x
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER

## A file was chosen: its sheet comes onto the bench.
func choose(page: String) -> void:
	if _joined or leaving:
		return
	_page = page
	for n in files:
		files[n].stay_out = n == page
	_clear_news()
	_show_sheet()
	if page == "docket":
		_refresh()
	if _shown == page:
		var first := first_on_sheet()
		if first is InkField or not files[page].is_hovered():
			first.grab_focus()

# lays down the sheet that belongs there now, if it isn't there yet
func _show_sheet() -> void:
	var want := _page if _open_for_business() else "closed"
	if want == _shown:
		return
	var had := _shown != ""
	_shown = want
	for n in pages:
		pages[n].visible = n == want
	if want == "":
		sheet.slide(Vector2.ZERO, far(SHEET_OFF), MenuFeel.SCREEN_OUT, Tween.EASE_IN)
		under.visible = false
		return
	sheet.visible = true
	under.visible = had
	under.fly = Vector2.ZERO
	sheet.wipe()
	sheet.slide(far(SHEET_OFF), Vector2.ZERO, MenuFeel.SHEET_SWAP if had else MenuFeel.SCREEN_IN)
	Desk.play("form_open")
	if want == "docket":
		_deal_rows = true
		_show_rooms()
	_link()

# a connection that's still being made isn't a closed court yet
func _open_for_business() -> bool:
	return NetworkManager.is_open() or (_grace > 0.0 and NetworkManager.socket.get_ready_state() == WebSocketPeer.STATE_CONNECTING)

func first_on_sheet() -> Control:
	match _shown:
		"open": return name_input
		"code": return id_input
		"docket": return _rows[0] as Control if not _rows.is_empty() else open_one_btn as Control
		"closed": return retry_btn
	return files.open

## The one line of news on the current sheet.
func _tell(text: String, bad := false) -> void:
	if _shown == "":
		return
	say[_shown].text = text
	say[_shown].add_theme_color_override("font_color", PaperSheet.RED if bad else CaseFile.INK)
	if _shown == "docket":
		_place_password()

func _clear_news() -> void:
	_clear_ink()
	for n in say:
		say[n].text = ""
	if sel_pw:
		sel_pw.placeholder_text = "Locked. Password?"
		_place_password()

func _clear_ink() -> void:
	if _joined:
		return
	sheet.wipe()
	for r in _rows:
		r.make_room(0.0)

# a locked room's password goes where the news goes, so only one of them shows
func _place_password() -> void:
	var row := _selected_row()
	sel_pw.visible = row != null and row.locked and say.docket.text == ""

# --------------------------------------------------
# asking the server
# --------------------------------------------------

func _on_create() -> void:
	var rname := name_input.text.strip_edges()
	if rname == "":
		_missing("Every case needs a name.", name_input)
		return
	_ask("CREATE_ROOM", {
		"username": GameState.username,
		"appearance": GameState.appearance(),
		"name": rname,
		"password": pw_input.text,
		"is_public": public_tick.button_pressed,
	}, "Opening the case...")

func _on_join_id() -> void:
	var code := _plain(id_input.text)
	if code.length() < GameState.CODE_LENGTH:
		_missing("A room code has %d letters." % GameState.CODE_LENGTH, id_input)
		return
	_join(code, join_pw_input.text)

func _on_join_selected() -> void:
	if _selected_id == "":
		_missing("Pick a case from the list.", null)
		return
	_join(_selected_id, sel_pw.text)

func _join(room_id: String, password: String) -> void:
	_ask("JOIN_ROOM", {
		"room_id": room_id,
		"username": GameState.username,
		"appearance": GameState.appearance(),
		"password": password,
	}, "Joining...")

func _ask(type: String, payload: Dictionary, news: String) -> void:
	if _waiting > 0.0 or _joined or leaving:
		return
	_waiting = MenuFeel.ANSWER_WAIT
	_join_pw = payload.password
	_clear_ink()
	_tell(news)
	NetworkManager.send(type, payload)

func _missing(text: String, field: InkField) -> void:
	if _waiting > 0.0 or _joined or leaving:
		return
	_tell(text, true)
	sheet.refuse()
	if field:
		field.grab_focus()

func _refresh() -> void:
	_next_look = MenuFeel.ROOMS_EVERY
	NetworkManager.send("LIST_ROOMS", {})

func _on_refresh() -> void:
	Desk.play("page")
	_deal_rows = true
	_refresh()

# a code is the same with or without capitals and spaces
func _plain(text: String) -> String:
	return RegEx.create_from_string("\\s").sub(text, "", true).to_upper()

func _on_code_typed(text: String) -> void:
	var code := _plain(text)
	if code != text:
		var caret := _plain(text.left(id_input.caret_column)).length()
		id_input.text = code
		id_input.caret_column = caret

## Friends copy whole sentences: picks the code out of them. "" = there's none.
func code_in(text: String) -> String:
	var code := _plain(text)
	if code.length() <= GameState.CODE_LENGTH:
		return code
	for capitals: String in ["", "(?i)"]:                  # QWERT in capitals first, then qwert
		var found := RegEx.create_from_string(capitals + "\\b[A-HJKMNP-Z]{%d}\\b" % GameState.CODE_LENGTH).search_all(text)
		if not found.is_empty():
			return found[-1].get_string().to_upper()
	return ""

func _on_paste() -> void:
	paste(DisplayServer.clipboard_get())

func paste(text: String) -> void:
	var code := code_in(text)
	if code == "":
		_missing("There's no room code to paste.", id_input)
		return
	id_input.text = code
	id_input.caret_column = code.length()
	_clear_news()
	Desk.play("type")
	join_id_btn.grab_focus()

func _on_retry() -> void:
	if _knocking > 0.0 or NetworkManager.is_open():
		return
	_grace = 0.0
	_knocking = MenuFeel.ANSWER_WAIT
	Desk.play("knock")
	_tell("Knocking...")
	NetworkManager.reconnect()

func _process(delta: float) -> void:
	if leaving or _joined:
		return
	_grace -= delta
	if _open_for_business() == (_shown == "closed"):      # the line went dead, or is back
		_waiting = 0.0
		_knocking = 0.0
		say.closed.text = ""
		_show_sheet()
		_refresh()
	if _knocking > 0.0:
		_knocking -= delta
		if _knocking <= 0.0:
			_tell("Nobody opened. Try again.", true)
	if _waiting > 0.0:
		_waiting -= delta
		if _waiting <= 0.0:
			_tell("No answer. Try again.", true)
	_next_look -= delta
	if _shown == "docket" and _next_look <= 0.0:
		_refresh()

# --------------------------------------------------
# the server answers
# --------------------------------------------------

func _on_message(msg: Dictionary) -> void:
	var p: Dictionary = msg.get("payload", {})
	match msg.get("type", ""):
		"ROOM_LIST":
			_populate(p.get("rooms", []))
		"ROOM_JOINED":
			if not leaving:
				_enter_room(str(p.get("room_id", "")))
		"ERROR":
			if not leaving:
				_refused(str(p.get("reason", "unknown")))

func _enter_room(room_id: String) -> void:
	GameState.room_code = room_id
	GameState.room_password = _join_pw
	GameState.role = ""
	_joined = true
	set_items_active(false)
	_tell("")
	_stamp("ink_filed" if _shown == "open" else "ink_admitted")
	var tw := create_tween()
	tw.tween_interval(MenuFeel.IMPACT_AT + MenuFeel.ADMIT_HOLD)
	tw.tween_callback(leave_to.bind("lobby"))

# on the chosen row of the docket, or on the free spot of the other sheets
func _stamp(ink: String) -> void:
	var wide := MenuFeel.art(ink).get_width()
	var spot := Vector2(LEFT + LINE - wide - 1, 122 if _joined else 60)
	var row := _selected_row()
	if _shown == "docket" and row:
		scroll.ensure_control_visible(row)
		spot = Vector2(LEFT + DocketRow.LOCK_AT.x - wide - 4, LIST_Y + row.at.y - scroll.scroll_vertical / MenuFeel.ART - 1)
		row.make_room(wide)
	sheet.stamp(ink, spot)

func _refused(reason: String) -> void:
	_waiting = 0.0
	_tell(ERR_TEXT.get(reason, "Error: %s" % reason), true)
	if ERR_INK.has(reason) and _shown in ["code", "docket"]:
		var ink: String = ERR_INK[reason]
		_stamp(ink)
	else:
		sheet.refuse()
	if reason == "WRONG_PASSWORD":
		var field := sel_pw if _shown == "docket" else join_pw_input
		field.text = ""             # not clear(): that counts as typing and wipes the ink
		if _shown == "docket":
			_tell("")
			field.placeholder_text = "Wrong password. Try again."
		field.grab_focus()
	elif reason == "ROOM_FULL" or reason == "ROOM_NOT_FOUND" or reason == "ROOM_IN_GAME":
		_refresh()

# --------------------------------------------------
# the public docket
# --------------------------------------------------

func _populate(list: Array) -> void:
	if list == _rooms and _listed and not _deal_rows:
		return
	_rooms = list
	_listed = true
	files.docket.set_note("No cases today." if list.is_empty() else ("1 case open" if list.size() == 1 else "%d cases open" % list.size()))
	_show_rooms()

func _show_rooms() -> void:
	var focused := -1
	for i in _rows.size():
		if _rows[i].has_focus():
			focused = i
		_rows[i].queue_free()
		room_list.remove_child(_rows[i])
	_rows.clear()
	for i in _rooms.size():
		var row := DocketRow.new(_rooms[i], i, ROW)
		room_list.add_child(row)
		row.pressed.connect(_select.bind(row))
		row.active = not leaving and not _joined
		_rows.append(row)
		if _deal_rows and _shown == "docket":
			row.fly = Vector2(180, 0)
			create_tween().tween_property(row, "fly", Vector2.ZERO, MenuFeel.SHEET_SWAP) \
				.set_delay(mini(i, ROWS_SHOWN) * MenuFeel.SCREEN_GAP).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	if _shown == "docket" and _listed:
		_deal_rows = false
	room_list.custom_minimum_size = Vector2(LINE + 2, ROW * _rows.size()) * MenuFeel.ART

	var keep := _selected_row()          # still there?
	if keep:
		keep.chosen = true
	elif _selected_id != "":
		_selected_id = ""
		sel_pw.text = ""
	var none := _rows.is_empty()
	empty.visible = none and _listed
	scroll.visible = not none
	open_one_btn.visible = none
	join_sel_btn.visible = not none
	join_sel_btn.usable = _selected_id != ""
	_place_password()
	if focused >= 0 and not none:
		_rows[mini(focused, _rows.size() - 1)].grab_focus()
	_link()

func _selected_row() -> DocketRow:
	for r in _rows:
		if r.room_id == _selected_id and _selected_id != "":
			return r
	return null

func _select(row: DocketRow) -> void:
	if row.room_id != _selected_id:
		sel_pw.text = ""
	_selected_id = row.room_id
	for r in _rows:
		r.chosen = r == row
	join_sel_btn.usable = true
	_clear_news()
	_link()
	if row.locked:
		sel_pw.grab_focus()

# --------------------------------------------------
# DeskScreen
# --------------------------------------------------

func go_back() -> void:
	if _joined:
		return
	if _waiting > 0.0:                   # the answer would find nobody here
		NetworkManager.send("LEAVE_ROOM", {})
	super()

func set_items_active(on: bool) -> void:
	super(on)
	for n in files:
		files[n].active = on
	for b: TagButton in [create_btn, paste_btn, join_id_btn, join_sel_btn, refresh_btn, open_one_btn, retry_btn]:
		b.enable(on)
	public_tick.active = on
	for r in _rows:
		r.active = on
	for f: InkField in [name_input, pw_input, id_input, join_pw_input, sel_pw]:
		f.editable = on
		if not on and f.has_focus():
			f.release_focus()
	_link()

func first_item() -> Control:
	return files.open

# Up/Down stay in one column, Right goes to the sheet, Left back to the files,
# Tab goes through everything.
func _link() -> void:
	var column: Array = files.values()
	column.append(back)
	var items: Array = []
	match _shown:
		"open": items = [name_input, pw_input, public_tick, create_btn]
		"code": items = [paste_btn, id_input, join_pw_input, join_id_btn]
		"docket":
			items.append_array(_rows)
			if sel_pw.visible:
				items.append(sel_pw)
			items.append_array([open_one_btn] if _rows.is_empty() else [join_sel_btn])
			items.append(refresh_btn)
		"closed": items = [retry_btn]
	chain(column)
	if not items.is_empty():
		chain(items)
		var first := first_on_sheet()
		for c: Control in column:
			c.focus_neighbor_right = c.get_path_to(first)
		for c: Control in items:
			c.focus_neighbor_left = c.get_path_to(files.get(_page, files.open))
	var all: Array = files.values() + items + [back]
	for i in all.size():
		all[i].focus_next = all[i].get_path_to(all[(i + 1) % all.size()])
		all[i].focus_previous = all[i].get_path_to(all[i - 1])
