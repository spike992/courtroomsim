extends Control
## How to Play: a short paged guide — overview + one page per role.

@onready var page_title: Label     = $Center/VBox/PageTitle
@onready var body: RichTextLabel   = $Center/VBox/Body
@onready var page_num: Label       = $Center/VBox/Nav/PageNum
@onready var prev_btn: Button      = $Center/VBox/Nav/PrevBtn
@onready var next_btn: Button      = $Center/VBox/Nav/NextBtn
@onready var back_btn: Button      = $Center/VBox/BackBtn

var _page := 0
var _pages := []

func _ready() -> void:
	_pages = [
		{
			"title": "How to Play", "color": "e8e4d8",
			"body": "[b]Plead the Fib[/b] is a 3-player courtroom game. One of you is the "
				+ "[color=#3b82f6]Judge[/color], one the [color=#ef4444]Prosecutor[/color], one the "
				+ "[color=#22c55e]Defendant[/color].\n\n"
				+ "Each case has a hidden truth — GUILTY or NOT GUILTY. You each get different private "
				+ "information. Argue it out through the phases:\n\n"
				+ "• [b]Opening[/b] — each side states its case\n"
				+ "• [b]Evidence[/b] — the sides take turns presenting 2 evidence cards each\n"
				+ "• [b]Witnesses[/b] — the sides take turns calling 3 witnesses each\n"
				+ "• [b]Debate[/b] — free argument; the judge may ask questions\n"
				+ "• [b]Verdict[/b] — the judge decides\n\n"
				+ "The judge is scored on whether the verdict matches the real truth."
		},
		{
			"title": "The Judge", "color": "3b82f6",
			"body": "You run the trial and decide the outcome.\n\n"
				+ "• You see the [b]public[/b] case file, not either side's secrets.\n"
				+ "• Use [b]Advance[/b] to move the trial through its phases. In the Evidence and "
				+ "Witness phases, [b]Next[/b] ends each side's turn.\n"
				+ "• You hold no evidence: you only see what the sides choose to show you.\n"
				+ "• In Debate you can ask the suggested questions and weigh both arguments.\n"
				+ "• Finally you deliver [b]GUILTY[/b] or [b]NOT GUILTY[/b].\n\n"
				+ "You win by reaching the [b]true[/b] verdict — not just the better-argued one. "
				+ "Watch for a story that's too clean."
		},
		{
			"title": "The Prosecutor", "color": "ef4444",
			"body": "You argue that the defendant is [b]guilty[/b].\n\n"
				+ "• You have a [b]private brief[/b]: the strongest attacks and the weaknesses to avoid.\n"
				+ "• You hold [b]4 evidence cards[/b] and present [b]2[/b]. Click a card to read its "
				+ "back, then explain it to the judge, out loud or in text.\n"
				+ "• In the Witness phase the sides take turns calling from one list of about 20. "
				+ "You call [b]3[/b] and ask each of them [b]2[/b] of their 3 questions.\n"
				+ "• Answers are fixed, but not every witness is on your side. Your case file has "
				+ "hints about who will help. A witness can only be called once.\n\n"
				+ "Close every escape route the defense opens."
		},
		{
			"title": "The Defendant", "color": "22c55e",
			"body": "You argue that you are [b]not guilty[/b].\n\n"
				+ "• Your [b]private brief[/b] has your alibi, its holes, and alternate suspects.\n"
				+ "• You don't have to prove innocence — just keep [b]reasonable doubt[/b] alive.\n"
				+ "• You hold [b]4 evidence cards[/b] and present [b]2[/b]. Cards marked BOTH SIDES "
				+ "are in the prosecution's file too: present one first and it's yours.\n"
				+ "• You call [b]3[/b] witnesses, taking turns with the prosecution. Read the hints "
				+ "in your file: some witnesses who look friendly will hurt you.\n\n"
				+ "Point at who else had motive, and never oversell a shaky alibi."
		},
	]

	prev_btn.pressed.connect(func(): _go(-1))
	next_btn.pressed.connect(func(): _go(1))
	back_btn.pressed.connect(func(): SceneRouter.goto("menu"))
	_render()

func _go(delta: int) -> void:
	_page = clampi(_page + delta, 0, _pages.size() - 1)
	_render()

func _render() -> void:
	var pg: Dictionary = _pages[_page]
	page_title.text = pg["title"]
	page_title.add_theme_color_override("font_color", Color("#" + str(pg["color"])))
	body.text = pg["body"]
	page_num.text = "%d / %d" % [_page + 1, _pages.size()]
	prev_btn.disabled = _page == 0
	next_btn.disabled = _page == _pages.size() - 1
