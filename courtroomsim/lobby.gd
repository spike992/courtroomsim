extends DeskScreen
## The lobby: the courtroom before the trial. Three seats (the same places as in
## the trial), a hallway for players without one, the room code on a slip of paper,
## and the host's sheet: which case, voice chat, and when to start.
##
## The server sends the whole room with every PLAYER_LIST_UPDATE; _render() shows
## it and animates whatever is different from the last one.

const SEATS := {
	"DEFENDANT":  Vector2(72, 42),
	"JUDGE":      Vector2(176, 34),
	"PROSECUTOR": Vector2(280, 42),
}
const HALL_AT := Vector2(4, 36)
const SIGN_AT := Vector2(4, 4)
const SLIP_AT := Vector2(130, 1)
const CODE_BOX := Vector2(9, 3)           # the first letter of the code, on the slip
const CODE_STEP := 20.0                   # from one printed box to the next
const SHEET_AT := Vector2(170, 151)
const LIST_AT := Vector2(184, 6)
const CHARACTER_AT := Vector2(8, 163)
const STAND_AT := Vector2(68, 163)
const READY_AT := Vector2(90, 188)
const GOLD := Color8(214, 165, 74)

const ERR_TEXT := {
	"ROLE_TAKEN": "That seat is taken.",
	"NOT_ALL_READY": "Everyone must be ready.",
	"ROLES_NOT_READY": "All three seats must be filled.",
	"NOT_HOST": "Only the host can do that.",
	"UNKNOWN_CASE": "That case no longer exists.",
	"ALREADY_STARTED": "The last trial isn't closed yet.",
	"NOT_IN_LOBBY": "Not until the last trial is closed.",
}

var room: Control                         # what stands behind the bench
var seats := {}                           # role -> Seat
var hall: Hall
var sign_board: Node2D
var room_name: Label
var slip: PaperSheet
var code_letters: Array[Label] = []       # one per box
var copy_btn: TagButton
var invite_btn: TagButton
var character_btn: TagButton
var stand_btn: TagButton
var ready_btn: TagButton
var sheet: PaperSheet                     # the host's sheet
var case_btn: DeskItem
var case_label: Label
var voice_box: TickBox
var start_btn: TagButton
var host_says: Label
var host_name: Label
var news: Label
var list: CaseList
var curtain: Control                      # catches clicks next to the open list

var _room := {}                           # the last PLAYER_LIST_UPDATE we showed
var _me := {}                             # my own entry in it
var _over := false                        # the last trial has ended, the room isn't reset yet
var _dead := false                        # the connection is gone
var _starting := 0.0                      # > 0: START was pressed, waiting for the server
var _news_left := 0.0                     # > 0: a piece of news is shown instead of the usual line
var _copied := 0.0
var _esc := 0.0                           # > 0: Esc was pressed once

func _ready() -> void:
	super()
	room = Control.new()
	room.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(room)
	move_child(room, courtroom.get_index() + 1)
	_build_room()
	_build_top()
	_build_desk()
	_layout()

	NetworkManager.message_received.connect(_on_message)
	_show_code(GameState.room_code)
	if not GameState.last_player_list.is_empty():
		_render(GameState.last_player_list, false)
	else:
		_refresh()

	put(sign_board, Vector2(0, -60))
	put(slip, Vector2(0, -60))
	put(hall, Vector2(-80, 0))
	for role in SEATS:                           # they rise from behind the bench
		put(seats[role], Vector2(0, 130))
	put(character_btn, Vector2(0, 70))
	put(stand_btn, Vector2(0, 70))
	put(ready_btn, Vector2(0, 70))
	put(sheet, Vector2(0, 80))
	Desk.murmur(MenuFeel.MURMUR_SCENES[scene_file_path])      # silent after the last trial
	arrive()

func _layout() -> void:
	super()
	if room:
		room.position = stage.position
	if curtain:
		curtain.position = -stage.position
		curtain.size = size

# --------------------------------------------------
# building it
# --------------------------------------------------

func _build_room() -> void:
	hall = Hall.new()
	hall.position = HALL_AT * MenuFeel.ART
	room.add_child(hall)
	for role: String in SEATS:
		var s := Seat.new(role, SEATS[role])
		room.add_child(s)
		s.pressed.connect(_on_seat_pressed.bind(role))
		seats[role] = s

func _build_top() -> void:
	sign_board = Node2D.new()
	sign_board.position = SIGN_AT * MenuFeel.ART
	room.add_child(sign_board)
	for x in [8, 107]:
		var chain_ := ArtSprite.new("plaque_chain")
		chain_.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		chain_.region_enabled = true
		chain_.region_rect = Rect2(0, 0, chain_.texture.get_width(), Plaque.CHAIN_LENGTH)
		chain_.at = Vector2(x, 2 - Plaque.CHAIN_LENGTH)
		sign_board.add_child(chain_)
	var board := ArtSprite.new("room_sign")
	var shade := board.as_shadow()
	shade.at = Vector2(3, 4)
	sign_board.add_child(shade)
	sign_board.add_child(board)
	room_name = Label.new()
	room_name.position = Vector2(8, 0) * MenuFeel.ART
	room_name.size = Vector2(104, 28) * MenuFeel.ART
	room_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	room_name.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	room_name.clip_text = true
	room_name.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	room_name.mouse_filter = Control.MOUSE_FILTER_IGNORE
	room_name.add_theme_color_override("font_color", GOLD)
	room_name.add_theme_constant_override("line_spacing", -3)
	sign_board.add_child(room_name)

	slip = PaperSheet.new("id_slip", SLIP_AT)
	slip.shadow_at = Vector2(2, 3)
	stage.add_child(slip)
	for i in GameState.CODE_LENGTH:
		# 2 px wider than the box: the font leaves that much free after a letter
		var letter := slip.write("", CODE_BOX + Vector2(i * CODE_STEP, 0), 60, IdCard.PEN)
		letter.size.x = (CODE_STEP + 2) * MenuFeel.ART
		letter.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		code_letters.append(letter)
	copy_btn = TagButton.new("Copy code", Vector2(111, 6), true)
	slip.add_child(copy_btn)
	copy_btn.pressed.connect(_on_copy)
	invite_btn = TagButton.new("Steam invite", Vector2(168, 4))
	slip.add_child(invite_btn)
	invite_btn.visible = SteamManager.steam_enabled      # the overlay only exists there
	if not invite_btn.visible:
		slip.write("Friends join", Vector2(170, 3))
		slip.write("with this code.", Vector2(170, 14))
	invite_btn.pressed.connect(SteamManager.invite_friends)

func _build_desk() -> void:
	character_btn = TagButton.new("Character", CHARACTER_AT, true)
	stand_btn = TagButton.new("Stand up", STAND_AT, true)
	ready_btn = TagButton.new("I'm ready", READY_AT)
	for b in [character_btn, stand_btn, ready_btn]:
		stage.add_child(b)
	character_btn.pressed.connect(_on_character)
	stand_btn.pressed.connect(func(): NetworkManager.send("SELECT_ROLE", {"role": ""}))
	ready_btn.pressed.connect(func(): NetworkManager.send("SET_READY", {"ready": not _me.get("ready", false)}))

	sheet = PaperSheet.new("order_sheet", SHEET_AT)
	stage.add_child(sheet)
	case_btn = DeskItem.new()
	case_btn.art = "case_line"
	case_btn.frames = 3
	case_btn.state_frames = true
	case_btn.flat = true
	case_btn.slide = Vector2.ZERO
	case_btn.at = Vector2(9, 4)
	sheet.add_child(case_btn)
	case_btn.pressed.connect(_open_list)
	case_label = sheet.write("", Vector2(11, 6), 30, IdCard.PEN)
	case_label.size.x = 174 * MenuFeel.ART
	case_label.clip_text = true
	case_label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	voice_box = TickBox.new("Voice chat", Vector2(11, 25))
	sheet.add_child(voice_box)
	voice_box.toggled.connect(func(on): NetworkManager.send("SET_VOICE_CHAT", {"enabled": on}))
	start_btn = TagButton.new("Start trial", Vector2(120, 21))
	sheet.add_child(start_btn)
	start_btn.pressed.connect(_on_start)
	host_says = sheet.write("The host decides:", Vector2(104, 22))
	host_name = sheet.write("", Vector2(104, 33), 30, IdCard.PEN)
	for l: Label in [host_says, host_name]:
		l.size.x = 94 * MenuFeel.ART
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	host_name.clip_text = true
	host_name.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	news = sheet.write("", Vector2(10, 49))
	news.size.x = 188 * MenuFeel.ART
	news.clip_text = true
	news.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS

	curtain = Control.new()
	curtain.visible = false
	stage.add_child(curtain)
	curtain.gui_input.connect(func(e: InputEvent):
		if e is InputEventMouseButton and e.pressed:
			list.put_away())
	list = CaseList.new(LIST_AT)
	stage.add_child(list)
	list.picked.connect(_on_case_selected)
	list.closed.connect(func():
		curtain.visible = false
		set_items_active(not leaving)
		if not leaving and case_btn.active:
			case_btn.grab_focus())

# --------------------------------------------------
# the server
# --------------------------------------------------

func _on_message(msg: Dictionary) -> void:
	if leaving:
		return
	var p: Dictionary = msg.get("payload", {})
	match msg.get("type", ""):
		"PLAYER_LIST_UPDATE":
			_render(p, true)
		"ERROR":
			_starting = 0.0
			var reason := str(p.get("reason", "unknown"))
			_refresh()
			_tell(ERR_TEXT.get(reason, "Error: %s" % reason), PaperSheet.RED)
			sheet.refuse()

func _on_seat_pressed(role: String) -> void:
	NetworkManager.send("SELECT_ROLE", {"role": role})

func _on_copy() -> void:
	DisplayServer.clipboard_set(GameState.room_code)
	Desk.play("pen")
	copy_btn.set_text("Copied!")
	_copied = MenuFeel.COPIED_HOLD

func _on_character() -> void:
	GameState.character_return = "lobby"
	leave_to("character")

func _on_case_selected(case_id: String) -> void:
	NetworkManager.send("SET_CASE", {"case_id": case_id})

func _on_start() -> void:
	if _starting > 0.0:
		return
	_starting = MenuFeel.ANSWER_WAIT
	if _over:
		# same seats again; everyone comes back here with a clean slate
		NetworkManager.send("REMATCH", {"rotate_roles": false})
	else:
		NetworkManager.send("START_GAME", {})
	_refresh()

## Leaves the room for good.
func go_back() -> void:
	if leaving:
		return
	NetworkManager.send("LEAVE_ROOM", {})
	GameState.role = ""
	GameState.room_code = ""
	GameState.is_host = false
	GameState.players_by_role.clear()
	GameState.last_player_list = {}
	GameState.game_result = {}
	leave_to("menu")

# --------------------------------------------------
# showing the room
# --------------------------------------------------

func _render(p: Dictionary, animated: bool) -> void:
	var before := _room
	_room = p
	var players: Array = p.get("players", [])
	var host_id := str(p.get("host_id", ""))
	GameState.is_host = GameState.client_id == host_id
	# this list is from before the trial if we came back from the verdict
	var was_over := _over
	_over = not GameState.game_result.is_empty() or str(p.get("room_status", "LOBBY")) != "LOBBY"
	if was_over and not _over:
		_starting = 0.0                          # that was the answer to "New trial"

	_me = {}
	var by_role := {}
	var standing := []
	for pl: Dictionary in players:
		if _over:
			pl = pl.duplicate()
			pl["ready"] = false                  # it was meant for the last trial
		if str(pl.get("id", "")) == GameState.client_id:
			_me = pl
		if pl.get("role"):
			by_role[pl.role] = pl
		else:
			standing.append(pl)
	GameState.role = str(_me.role) if _me.get("role") else ""

	for role: String in seats:
		var pl: Dictionary = by_role.get(role, {})
		var id := str(pl.get("id", ""))
		seats[role].seat_player(pl, id == host_id, id == GameState.client_id, animated)
	hall.show_waiting(standing, GameState.client_id, animated)

	var title := str(p.get("room_name", ""))
	_show_title(title if title != "" else "Lobby")
	_show_code(str(p.get("room_code", GameState.room_code)))
	var settings: Dictionary = p.get("settings", {})
	voice_box.tick(settings.get("voice_chat_enabled", false))
	var case_was := case_label.text
	case_label.text = _case_title(str(settings.get("case_id", "")))
	if animated:
		if case_was != case_label.text and not GameState.is_host:
			Desk.play("pen")
		_report(before, players)
		if before.get("players", []).size() == players.size() and _why() == "":
			_news_left = 0.0                     # everyone is ready: that's worth more than old news
	_refresh()

# who came and who left since the last list
func _report(before: Dictionary, players: Array) -> void:
	var was := {}
	for pl: Dictionary in before.get("players", []):
		was[str(pl.get("id", ""))] = pl
	for pl: Dictionary in players:
		if not was.erase(str(pl.get("id", ""))):
			_tell("%s joined." % pl.get("username", "?"), IdCard.PEN)
	for id: String in was:
		var text := "%s left." % was[id].get("username", "?")
		if id == str(before.get("host_id", "")) and GameState.is_host:
			text = "%s left. You're the host now." % was[id].get("username", "?")
		_tell(text, IdCard.PEN)
		if was[id].get("role"):
			hall.let_out()

func _show_title(text: String) -> void:
	var font := room_name.get_theme_font("font")
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 60).x
	var lines := IdCard.wrap_name(text, 102.0)
	room_name.add_theme_font_size_override("font_size", 60 if wide <= room_name.size.x else 30)
	room_name.text = text if wide <= room_name.size.x or lines[1] == "" else "\n".join(lines)

# the ID is too long for one line; it breaks after the third group
func _show_code(code: String) -> void:
	for i in code_letters.size():
		code_letters[i].text = code.substr(i, 1)

func _case_title(case_id: String) -> String:
	for c: Dictionary in _room.get("cases", []):
		if str(c.get("case_id", "")) == case_id:
			return str(c.get("title", ""))
	return "Any case: surprise " + ("us" if GameState.is_host else "you")

func _name_of(id: String) -> String:
	for pl: Dictionary in _room.get("players", []):
		if str(pl.get("id", "")) == id:
			return str(pl.get("username", "?"))
	return "?"

## Everything that depends on the state of the room, without the animations.
func _refresh() -> void:
	var host := GameState.is_host
	var seated: bool = GameState.role != ""
	var ready: bool = _me.get("ready", false)
	var open: bool = not leaving and not _dead and not list.open
	for role: String in seats:
		var s: Seat = seats[role]
		# a new seat only while you haven't said you're ready in the old one
		s.active = open and s.is_free() and not ready and not _over
		s.disabled = not s.active
	stand_btn.usable = seated and not _over and not _dead
	ready_btn.usable = seated and not _over and not _dead
	ready_btn.set_text("Not ready" if ready else "I'm ready")
	character_btn.usable = not _over and not _dead
	invite_btn.usable = not _dead
	case_btn.visible = host
	case_btn.active = open and host and not _over
	case_btn.disabled = not case_btn.active
	case_btn.modulate.a = 0.4 if _over or _dead else 1.0      # locked, and looks it
	voice_box.active = open and host
	voice_box.disabled = not voice_box.active
	voice_box.modulate.a = 1.0 if host else 0.6
	start_btn.visible = host
	start_btn.set_text("New trial" if _over else "Start trial")
	start_btn.usable = host and not _dead and (_over or _why() == "") and _starting <= 0.0
	host_says.visible = not host
	host_name.visible = not host
	host_name.text = _name_of(str(_room.get("host_id", "")))
	if _news_left <= 0.0:
		_usual_news()
	_link()

## What the trial is still waiting for, "" if it can start. The first thing you
## can do something about comes first.
func _why() -> String:
	var players: Array = _room.get("players", [])
	if _dead:
		return "Connection lost. Go back."
	if _over:
		return "That trial is over. Open a new one?" if GameState.is_host else "That trial is over. Up to the host."
	if GameState.role == "":
		return "Take a seat."
	if players.size() < 3:
		var n := 3 - players.size()
		return "Waiting for %d more player%s." % [n, "" if n == 1 else "s"]
	var standing := players.filter(func(pl): return not pl.get("role"))
	if not standing.is_empty():
		return _who(standing, "needs a seat.", "need a seat.")
	if not _me.get("ready", false):
		return "Press \"I'm ready\" when you are."
	var slow := players.filter(func(pl): return not pl.get("ready", false))
	if not slow.is_empty():
		return _who(slow, "isn't ready yet.", "aren't ready yet.")
	return ""

# names if they fit on the line, otherwise how many
func _who(players: Array, one: String, more: String) -> String:
	var names := " and ".join(players.map(func(pl): return str(pl.get("username", "?"))))
	var text := "%s %s" % [names, one if players.size() == 1 else more]
	var wide := news.get_theme_font("font").get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x
	if wide <= news.size.x:
		return text
	return "%d player%s %s" % [players.size(), "" if players.size() == 1 else "s", one if players.size() == 1 else more]

func _usual_news() -> void:
	var text := _why()
	if _starting > 0.0:
		text = "All rise..."
	elif text == "":
		text = "Everyone is ready. Start the trial!" if GameState.is_host else "Everyone is ready. The host can start."
	news.text = text
	news.add_theme_color_override("font_color", PaperSheet.RED if _dead else CaseFile.INK)

func _tell(text: String, color: Color) -> void:
	news.text = text
	news.add_theme_color_override("font_color", color)
	_news_left = MenuFeel.NEWS_HOLD

func _process(delta: float) -> void:
	if leaving:
		return
	if not _dead and not NetworkManager.is_open():      # the server has thrown us out by now
		_dead = true
		_starting = 0.0
		_news_left = 0.0
		list.put_away()
		set_items_active(true)
		sheet.refuse()
	if _starting > 0.0:
		_starting -= delta
		if _starting <= 0.0:
			_refresh()
			_tell("No answer. Try again.", PaperSheet.RED)
	if _news_left > 0.0:
		_news_left -= delta
		if _news_left <= 0.0:
			_usual_news()
	if _copied > 0.0:
		_copied -= delta
		if _copied <= 0.0:
			copy_btn.set_text("Copy code")
	_esc -= delta

# --------------------------------------------------
# the list of cases
# --------------------------------------------------

func _open_list() -> void:
	if list.open or leaving:
		return
	curtain.visible = true
	list.bring(_room.get("cases", []), str(_room.get("settings", {}).get("case_id", "")), far(Vector2(210, 0)))
	set_items_active(true)

# --------------------------------------------------
# keyboard and Esc
# --------------------------------------------------

# leaving throws you out of the room, so a stray Esc only asks
func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") and not leaving:
		if list.open:
			get_viewport().set_input_as_handled()
			list.put_away()
			return
		if _esc <= 0.0:
			get_viewport().set_input_as_handled()
			_esc = MenuFeel.LEAVE_TWICE
			back.grab_focus()
			_tell("Esc again to leave the room.", CaseFile.INK)
			return
	super(event)

func set_items_active(on: bool) -> void:
	super(on and not list.open)
	var usable := on and not list.open
	for b: TagButton in [copy_btn, invite_btn, character_btn, stand_btn, ready_btn, start_btn]:
		b.enable(usable)
	_refresh()

func first_item() -> Control:
	if list.open:
		return list.first_row()
	if GameState.role == "":
		for role in ["JUDGE", "DEFENDANT", "PROSECUTOR"]:
			if seats[role].active:
				return seats[role]
	return ready_btn if ready_btn.active else back as Control

# rows from top to bottom; left and right move within a row, Tab goes through all
func _link() -> void:
	var on := func(c: DeskItem) -> bool: return c.active and c.visible
	var rows := [
		[copy_btn, invite_btn].filter(on),
		[seats.DEFENDANT, seats.JUDGE, seats.PROSECUTOR].filter(on),
		[character_btn, stand_btn, case_btn].filter(on),
		[back, ready_btn, voice_box, start_btn].filter(on),
	].filter(func(r): return not r.is_empty())
	var all: Array[Control] = []
	for r in rows.size():
		var row: Array = rows[r]
		for i in row.size():
			var c: Control = row[i]
			all.append(c)
			c.focus_neighbor_left = c.get_path_to(row[maxi(i - 1, 0)])
			c.focus_neighbor_right = c.get_path_to(row[mini(i + 1, row.size() - 1)])
			c.focus_neighbor_top = c.get_path_to(_nearest(c, rows[maxi(r - 1, 0)]))
			c.focus_neighbor_bottom = c.get_path_to(_nearest(c, rows[mini(r + 1, rows.size() - 1)]))
	for i in all.size():
		all[i].focus_next = all[i].get_path_to(all[(i + 1) % all.size()])
		all[i].focus_previous = all[i].get_path_to(all[i - 1])

func _nearest(from: Control, row: Array) -> Control:
	if from in row:
		return from
	var x := from.global_position.x + from.size.x / 2.0
	var best: Control = row[0]
	for c: Control in row:
		if absf(c.global_position.x + c.size.x / 2.0 - x) < absf(best.global_position.x + best.size.x / 2.0 - x):
			best = c
	return best
