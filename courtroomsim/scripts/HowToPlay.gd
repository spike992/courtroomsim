extends DeskScreen
## How to Play: the court handbook, stapled at the top. One tab per role, pages
## turn with the tags, the tabs or Left/Right.

const BOOK_AT := Vector2(44, 4)
const TAB_AT := Vector2(228, 34)          # first tab, on the book
const TAB_PITCH := 28.0
const TABS := [
	{"name": "The Trial", "art": "handbook_tab_trial", "color": Color8(138, 88, 24)},
	{"name": "Judge", "art": "handbook_tab_judge", "color": Color8(47, 82, 127)},
	{"name": "Prosecutor", "art": "handbook_tab_prosecutor", "color": Color8(158, 43, 47)},
	{"name": "Defendant", "art": "handbook_tab_defendant", "color": Color8(36, 98, 66)},
]
# frames of handbook_doodles.png
enum { MASKS, SCALES, GAVEL, MAGNIFIER, CARDS, WITNESS, CLOCK, DOOR }

# *word* is printed in the colour of the tab
const PAGES := [
	{"tab": 0, "title": "One of You Lies", "doodle": MASKS, "text": [
		"Three players: a judge, a prosecutor and a defendant.",
		"Every case has a hidden truth: *GUILTY* or *NOT GUILTY*.",
		"Each of you knows something the others don't."]},
	{"tab": 0, "title": "Five Phases", "doodle": CLOCK, "text": [
		"*Opening*: state your case.",
		"*Evidence*: 2 cards per side.",
		"*Witnesses*: 3 calls per side.",
		"*Debate*: everyone argues.",
		"*Verdict*: the judge decides."]},
	{"tab": 0, "title": "The Score", "doodle": SCALES, "text": [
		"The judge is scored on the *truth*: does the verdict match what really happened?",
		"The other two only want the verdict to go their way."]},

	{"tab": 1, "title": "Run the Trial", "doodle": GAVEL, "text": [
		"*Advance* moves the trial to its next phase.",
		"*Next* ends a side's turn in Evidence and Witnesses.",
		"At the end you rule: *GUILTY* or *NOT GUILTY*."]},
	{"tab": 1, "title": "What You Know", "doodle": MAGNIFIER, "text": [
		"You read the *public* case file, but neither side's secrets.",
		"You hold no evidence. You see only what the sides show you."]},
	{"tab": 1, "title": "Find the Truth", "doodle": MASKS, "text": [
		"In Debate you can ask the suggested questions.",
		"Only the *true* verdict wins, not the better speech.",
		"Beware of a story that's too clean."]},

	{"tab": 2, "title": "Prove Guilt", "doodle": SCALES, "text": [
		"You argue that the defendant is *guilty*.",
		"Your *private brief* has your best attacks and the weak spots to avoid.",
		"Close every escape route the defense opens."]},
	{"tab": 2, "title": "Your Evidence", "doodle": CARDS, "text": [
		"You hold *4 cards*, present *2*.",
		"Click a card to read its back.",
		"Then explain it to the judge, out loud or in text."]},
	{"tab": 2, "title": "Your Witnesses", "doodle": WITNESS, "text": [
		"Both sides call from the same list of 20 or so, and nobody twice.",
		"You call *3* and ask each *2* of their 3 questions.",
		"Answers are fixed. Your file hints at who will help."]},

	{"tab": 3, "title": "Stay Free", "doodle": DOOR, "text": [
		"You claim you're *not guilty*.",
		"Your *private brief* has your alibi, its holes and other suspects.",
		"No need to prove innocence: keep *reasonable doubt* alive."]},
	{"tab": 3, "title": "Your Evidence", "doodle": CARDS, "text": [
		"You hold *4 cards*, present *2*.",
		"*BOTH SIDES* cards are in the prosecutor's file too.",
		"Present one first and it's yours."]},
	{"tab": 3, "title": "Your Witnesses", "doodle": WITNESS, "text": [
		"You call *3*, in turns with the prosecutor.",
		"Read the hints in your file: some who look friendly will hurt you."]},
	{"tab": 3, "title": "Talk Your Way Out", "doodle": MASKS, "text": [
		"Point at who else had a *motive*.",
		"Never oversell a shaky alibi."]},
]

var book: PaperSheet
var prev_btn: TagButton
var next_btn: TagButton
var _tabs: Array[DeskItem] = []
var _title: Label
var _body: RichTextLabel
var _doodle: ArtSprite
var _number: Label
var _flip: ArtSprite
var _flip_tween: Tween
var _page := 0

func _ready() -> void:
	super()
	for i in TABS.size():                     # under the book, sticking out
		var t := DeskItem.new()
		t.art = TABS[i].art
		t.frames = 3
		t.state_frames = true
		t.at = BOOK_AT + TAB_AT + Vector2(0, i * TAB_PITCH)
		t.slide = Vector2(6, 0)
		stage.add_child(t)
		t.write(TABS[i].name, Vector2(13, 6), 30, Color8(246, 240, 222))
		t.pressed.connect(func(): _open(_first_of(i)))
		_tabs.append(t)
	book = PaperSheet.new("handbook", BOOK_AT)
	stage.add_child(book)
	_title = book.write("", Vector2(12, 10), 60)
	var cover := book.write("Court Handbook", Vector2(0, 0), 30, InkField.HINT)
	cover.size.x = 226 * MenuFeel.ART
	cover.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_body = RichTextLabel.new()
	_body.bbcode_enabled = true
	_body.scroll_active = false
	_body.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_body.position = Vector2(12, 37) * MenuFeel.ART
	_body.size = Vector2(154, 112) * MenuFeel.ART
	_body.add_theme_font_size_override("normal_font_size", 30)
	_body.add_theme_color_override("default_color", CaseFile.INK)
	_body.add_theme_constant_override("line_separation", 0)
	_body.add_theme_constant_override("paragraph_separation", int(6 * MenuFeel.ART))
	book.add_child(_body)
	_doodle = ArtSprite.new("handbook_doodles", 8)
	_doodle.at = Vector2(170, 38)
	book.add_child(_doodle)
	prev_btn = TagButton.new("Previous", Vector2(42, 146), true)
	next_btn = TagButton.new("Next", Vector2(160, 146), true)
	book.add_child(prev_btn)
	book.add_child(next_btn)
	prev_btn.pressed.connect(func(): _turn(-1))
	next_btn.pressed.connect(func(): _turn(1))
	_number = book.write("", Vector2(98, 150))
	_number.size.x = 62 * MenuFeel.ART
	_number.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_flip = ArtSprite.new("handbook_turn", 5)
	_flip.at = Vector2(0, -64)
	_flip.visible = false
	book.add_child(_flip)

	for i in _tabs.size():
		put(_tabs[i], Vector2(340, 0))
	put(book, Vector2(340, 0))
	_link()
	_render()
	arrive()

func _first_of(tab: int) -> int:
	for i in PAGES.size():
		if PAGES[i].tab == tab:
			return i
	return 0

func _turn(delta: int) -> void:
	_open(clampi(_page + delta, 0, PAGES.size() - 1))

func _open(page: int) -> void:
	if page == _page or leaving:
		return
	var forward := page > _page
	_page = page
	if _flip_tween:
		_flip_tween.kill()
	Desk.play("page")
	_flip.visible = true
	_flip_tween = create_tween()
	if forward:                     # the new page is already there, the old one flies off
		_render()
	for i in 5:
		_flip_tween.tween_callback(func(): _flip.frame = i if forward else 4 - i)
		_flip_tween.tween_interval(MenuFeel.PAGE_FRAME)
	_flip_tween.tween_callback(func():
		_render()
		_flip.visible = false)

func _render() -> void:
	var pg: Dictionary = PAGES[_page]
	var tab: Dictionary = TABS[pg.tab]
	_title.text = pg.title
	_title.add_theme_color_override("font_color", tab.color)
	var paragraphs: Array = pg.text.map(func(line: String):
		var parts := line.split("*")
		for i in range(1, parts.size(), 2):
			parts[i] = "[color=#%s]%s[/color]" % [tab.color.to_html(false), parts[i]]
		return "".join(parts))
	_body.text = "\n".join(paragraphs)
	_doodle.frame = pg.doodle
	_number.text = "%d / %d" % [_page + 1, PAGES.size()]
	for i in _tabs.size():
		_tabs[i].stay_out = i == pg.tab
	for b in [[prev_btn, _page > 0], [next_btn, _page < PAGES.size() - 1]]:
		var had: bool = b[0].has_focus()
		b[0].usable = b[1]
		if had and not b[1]:        # the last page: the keyboard moves to the other tag
			(next_btn if b[0] == prev_btn else prev_btn).grab_focus.call_deferred()

func set_items_active(on: bool) -> void:
	super(on)
	for t in _tabs:
		t.active = on
	prev_btn.enable(on)
	next_btn.enable(on)

func first_item() -> Control:
	return next_btn if next_btn.usable else prev_btn

# Left and Right always turn the page, whatever has the focus
func _input(event: InputEvent) -> void:
	for a in [["ui_left", -1], ["ui_right", 1]]:
		if event.is_action_pressed(a[0]) and not leaving:
			get_viewport().set_input_as_handled()
			_turn(a[1])
			return
	super(event)

func _link() -> void:
	chain(_tabs + [prev_btn, next_btn, back])
