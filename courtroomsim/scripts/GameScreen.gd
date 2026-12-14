extends Control

@onready var background: TextureRect         = $Background
@onready var judge_panel: CharacterPanel    = $JudgePanel
@onready var defendant_panel: CharacterPanel = $DefendantPanel
@onready var prosecutor_panel: CharacterPanel = $ProsecutorPanel
@onready var left_panel: PanelContainer     = $LeftPanel
@onready var phase_label: Label             = $LeftPanel/VBox/PhaseLabel
@onready var chat_log: RichTextLabel        = $LeftPanel/VBox/ChatLog
@onready var input_area: VBoxContainer      = $InputArea
@onready var input: TextEdit                = $InputArea/Input
@onready var submit_btn: Button             = $InputArea/SubmitBtn
@onready var advance_btn: Button            = $ManageBtns/AdvanceBtn
@onready var questions_btn: Button          = $ManageBtns/QuestionsBtn
@onready var verdict_area: VBoxContainer    = $VerdictArea
@onready var verdict_input: TextEdit        = $VerdictArea/VerdictInput
@onready var guilty_btn: Button             = $VerdictArea/BtnRow/GuiltyBtn
@onready var not_guilty_btn: Button         = $VerdictArea/BtnRow/NotGuiltyBtn
@onready var witness_stand: ColorRect       = $WitnessStand
@onready var witness_name: Label            = $WitnessStand/WitnessName
@onready var witness_area: VBoxContainer    = $WitnessArea
@onready var witness_status: Label          = $WitnessArea/WitnessStatus
@onready var call_buttons: HBoxContainer     = $WitnessArea/CallButtons
@onready var question_buttons: VBoxContainer  = $WitnessArea/QuestionButtons
@onready var phase_banner: Label             = $PhaseBanner
@onready var intro_overlay: ColorRect        = $IntroOverlay
@onready var intro_vs: Label                 = $IntroOverlay/Center/VBox/VsLabel
@onready var intro_title: Label              = $IntroOverlay/Center/VBox/TitleLabel
@onready var intro_role: Label               = $IntroOverlay/Center/VBox/RoleLabel
@onready var briefing_overlay: ColorRect     = $BriefingOverlay
@onready var briefing_title: Label           = $BriefingOverlay/Board/Paper/Margin/VBox/Title
@onready var briefing_sub: Label             = $BriefingOverlay/Board/Paper/Margin/VBox/Sub
@onready var briefing_text: RichTextLabel    = $BriefingOverlay/Board/Paper/Margin/VBox/CaseText
@onready var briefing_countdown: Label       = $BriefingOverlay/Board/Paper/Margin/VBox/Footer/Countdown
@onready var begin_btn: Button               = $BriefingOverlay/Board/Paper/Margin/VBox/Footer/BeginBtn
@onready var close_file_btn: Button          = $BriefingOverlay/Board/Paper/Margin/VBox/Footer/CloseBtn
@onready var prev_page_btn: Button           = $BriefingOverlay/Board/Paper/Margin/VBox/Pager/PrevBtn
@onready var next_page_btn: Button           = $BriefingOverlay/Board/Paper/Margin/VBox/Pager/NextBtn
@onready var page_label: Label               = $BriefingOverlay/Board/Paper/Margin/VBox/Pager/PageLabel
@onready var talk_btn: Button                = $TopBar/TalkBtn
@onready var witness_picker: ColorRect       = $WitnessPicker
@onready var picker_sub: Label               = $WitnessPicker/Board/Paper/Margin/VBox/Sub
@onready var picker_grid: GridContainer      = $WitnessPicker/Board/Paper/Margin/VBox/Scroll/Grid
@onready var map_btn: Button                 = $TopBar/MapBtn
@onready var file_map_btn: Button            = $BriefingOverlay/Board/Paper/Margin/VBox/Footer/FileMapBtn
@onready var map_overlay: ColorRect          = $MapOverlay
@onready var case_map: CaseMap               = $MapOverlay/Board/Paper/Margin/VBox/CaseMap

const ROLE_COLOR := {
	"JUDGE": "3b82f6", "PROSECUTOR": "ef4444", "DEFENDANT": "22c55e"
}
const ROLE_TITLE := {
	"PROSECUTOR": "Prosecution", "DEFENDANT": "Defense"
}
const ROLE_FULL := {
	"JUDGE": "YOU ARE THE JUDGE", "PROSECUTOR": "YOU ARE THE PROSECUTOR", "DEFENDANT": "YOU ARE THE DEFENDANT"
}
const PHASE_TITLE := {
	"OPENING": "Opening Statements", "EVIDENCE": "Evidence", "WITNESS": "Witnesses",
	"DEBATE": "Debate", "VERDICT": "The Verdict"
}
# must match BRIEFING_MIN_SECONDS on the server
const BRIEFING_MIN := 20
# witness answers are neutral-colored: deciding whom they help is the players' job
const WITNESS_HEX := "e8dcc0"

# true once the active side has called its (one) witness for the current turn
var _called_this_turn: bool = false
var _questions_left: int = 0
var _intro_played: bool = false
var _type_queue: Array = []   # pending log writes; witness answers are typed out, one at a time
var _typing: bool = false
var _briefing_token: int = 0   # bumps to cancel a stale countdown
var _panel_by_role: Dictionary = {}
var _id_by_role: Dictionary = {}      # role -> client_id, for voice indicators and the gavel
var _muted_by_role: Dictionary = {}

func _ready() -> void:
	_load_background()
	judge_panel.setup("JUDGE",     GameState.players_by_role.get("JUDGE", "—"))
	defendant_panel.setup("DEFENDANT", GameState.players_by_role.get("DEFENDANT", "—"))
	prosecutor_panel.setup("PROSECUTOR", GameState.players_by_role.get("PROSECUTOR", "—"))
	for pair in [["JUDGE", judge_panel], ["DEFENDANT", defendant_panel], ["PROSECUTOR", prosecutor_panel]]:
		var tex := Characters.texture_for_appearance(GameState.appearance_by_role.get(pair[0], {}))
		if tex:
			pair[1].set_texture(tex)

	_style_panel(left_panel)

	submit_btn.pressed.connect(_on_submit)
	advance_btn.pressed.connect(func():
		advance_btn.disabled = true
		NetworkManager.send("ADVANCE_PHASE", {})
	)
	guilty_btn.pressed.connect(func(): _submit_verdict("GUILTY"))
	not_guilty_btn.pressed.connect(func(): _submit_verdict("NOT_GUILTY"))
	$TopBar/CaseDetailsBtn.pressed.connect(_show_case_details)
	questions_btn.pressed.connect(_show_questions)

	advance_btn.visible = false
	verdict_area.visible = false
	input_area.visible = false
	witness_stand.visible = false
	witness_area.visible = false
	phase_banner.visible = false
	intro_overlay.visible = false
	briefing_overlay.visible = false
	witness_picker.visible = false
	$WitnessPicker/Board/Paper/Margin/VBox/Footer/CloseBtn.pressed.connect(func(): witness_picker.visible = false)
	begin_btn.pressed.connect(_on_begin_trial)

	# the map: only for cases that define one; opens over the case file too
	map_overlay.visible = false
	map_btn.pressed.connect(_show_map)
	file_map_btn.pressed.connect(_show_map)
	$MapOverlay/Board/Paper/Margin/VBox/Header/CloseBtn.pressed.connect(func(): map_overlay.visible = false)
	_load_map()
	close_file_btn.pressed.connect(func(): briefing_overlay.visible = false)
	prev_page_btn.pressed.connect(_flip_page.bind(-1))
	next_page_btn.pressed.connect(_flip_page.bind(1))
	# a different window size fits a different amount per page
	briefing_text.resized.connect(func():
		if briefing_overlay.visible and not _flipping and not _file_sections.is_empty():
			_repaginate())

	# voice: push-to-talk button, the judge's gavel on the other two panels
	_panel_by_role = {"JUDGE": judge_panel, "PROSECUTOR": prosecutor_panel, "DEFENDANT": defendant_panel}
	talk_btn.button_down.connect(func(): VoiceChat.button_held = true)
	talk_btn.button_up.connect(func(): VoiceChat.button_held = false)
	for role in ["PROSECUTOR", "DEFENDANT"]:
		_panel_by_role[role].gavel_pressed.connect(func(): _bang_gavel(role))
	_apply_player_list(GameState.last_player_list)

	NetworkManager.message_received.connect(_on_message)

	if GameState.current_phase != "":
		_set_phase(GameState.current_phase)

func _set_phase(phase: String) -> void:
	GameState.current_phase = phase
	phase_label.text = phase.replace("_", " ")

	var is_judge := GameState.role == "JUDGE"

	input_area.visible    = false
	advance_btn.visible   = false
	advance_btn.disabled  = false
	verdict_area.visible  = false
	submit_btn.disabled   = false
	input.editable        = true
	input.text            = ""
	witness_area.visible  = false
	witness_picker.visible = false
	briefing_overlay.visible = false
	advance_btn.text      = "Advance Phase →"

	match phase:
		"BRIEFING":
			_show_briefing()
		"OPENING":
			input_area.visible  = not is_judge
			submit_btn.text     = "Submit Opening"
		"EVIDENCE":
			input_area.visible  = not is_judge
			advance_btn.visible = is_judge
			submit_btn.text     = "Submit Evidence"
		"WITNESS":
			advance_btn.visible = is_judge
			advance_btn.text    = "Next →"
			witness_area.visible = true
			_called_this_turn   = false
			witness_stand.visible = false
			_refresh_witness_ui()
		"DEBATE":
			input_area.visible    = true
			advance_btn.visible   = is_judge
			questions_btn.visible = is_judge and not GameState.questions_pool.is_empty()
			submit_btn.text       = "Ask Question" if is_judge else "Post Argument"
		"VERDICT":
			verdict_area.visible = is_judge
			if not is_judge:
				_append_log("", "COURT", "Waiting for the judge to deliver a verdict...")

	# feel: the case intro plays once when the round starts (over the briefing);
	# every later phase gets a banner
	if (phase == "BRIEFING" or phase == "OPENING") and not _intro_played:
		_intro_played = true
		_play_intro()
	elif phase != "BRIEFING":
		_show_banner(PHASE_TITLE.get(phase, phase.replace("_", " ")))

func _on_submit() -> void:
	var text := input.text.strip_edges()
	if text.is_empty():
		return
	match GameState.current_phase:
		"OPENING":
			NetworkManager.send("SUBMIT_OPENING", {"text": text})
			submit_btn.disabled = true
			submit_btn.text = "Submitted ✓"
			input.editable = false
		"EVIDENCE":
			NetworkManager.send("SUBMIT_EVIDENCE", {"text": text})
			input.text = ""
		"DEBATE":
			NetworkManager.send("SUBMIT_DEBATE", {"text": text})
			input.text = ""

func _submit_verdict(verdict: String) -> void:
	var explanation := verdict_input.text.strip_edges()
	NetworkManager.send("SUBMIT_VERDICT", {"verdict": verdict, "explanation": explanation})
	guilty_btn.disabled = true
	not_guilty_btn.disabled = true

func _on_message(msg: Dictionary) -> void:
	var p: Dictionary = msg.get("payload", {})
	match msg.get("type", ""):
		"PHASE_CHANGE":
			_set_phase(p.get("phase", ""))
		"OPENING_POSTED":
			_append_log(p.get("role", ""), p.get("username", ""), p.get("text", ""))
			_pulse(p.get("role", ""))
			GameState.openings[p.get("role", "")] = p.get("text", "")
		"ALL_OPENINGS_SUBMITTED":
			if GameState.role == "JUDGE":
				advance_btn.visible = true
		"EVIDENCE_REVEALED":
			_append_log(p.get("role", ""), p.get("username", ""), p.get("text", ""))
			_pulse(p.get("role", ""))
			GameState.evidence.append(p)
		"DEBATE_POSTED":
			_append_log(p.get("role", ""), p.get("username", ""), p.get("text", ""))
			_pulse(p.get("role", ""))
		"WITNESS_TURN":
			GameState.witness_turn = p.get("turn", "")
			GameState.witness_round = int(p.get("round", 1))
			witness_stand.visible = false
			_called_this_turn = false
			_clear_children(question_buttons)
			# the judge advanced the turn (no PHASE_CHANGE fires), so re-arm the button
			if GameState.role == "JUDGE":
				advance_btn.disabled = false
			_show_banner("%s's Witness  (%d of %d)" % [ROLE_TITLE.get(GameState.witness_turn, GameState.witness_turn),
				GameState.witness_round, int(p.get("rounds", 3))])
			_refresh_witness_ui()
			# it's your call: the list opens by itself
			if GameState.role == GameState.witness_turn:
				_open_witness_picker()
		"WITNESS_CALLED":
			_on_witness_called(p)
		"WITNESS_RESPONSE":
			_on_witness_response(p)
		"WITNESS_DISMISSED":
			_on_witness_dismissed(p)
		"PLAYER_LIST_UPDATE":
			_apply_player_list(p)
		"VOICE_MUTED":
			var side: String = ROLE_TITLE.get(p.get("role", ""), str(p.get("username", "")))
			_append_log("", "COURT", ("*BANG* The judge silences the %s." if p.get("muted", false)
				else "The judge lets the %s speak again.") % side.to_lower())
			judge_panel.pulse()
		"ERROR":
			if p.get("reason", "") == "TOO_EARLY" and GameState.current_phase == "BRIEFING":
				begin_btn.disabled = false
				briefing_countdown.text = "Give everyone a few more seconds..."

# --------------------------------------------------
# VOICE (push-to-talk, the judge's gavel)
# --------------------------------------------------

func _apply_player_list(pl: Dictionary) -> void:
	var voice_on := bool(pl.get("settings", {}).get("voice_chat_enabled", false))
	var is_judge := GameState.role == "JUDGE"
	_id_by_role.clear()
	_muted_by_role.clear()
	for p in pl.get("players", []):
		var r = p.get("role")
		if r != null and r != "":
			_id_by_role[r] = str(p.get("id", ""))
			_muted_by_role[r] = bool(p.get("muted", false))
	talk_btn.visible = voice_on
	for role in _panel_by_role:
		var panel: CharacterPanel = _panel_by_role[role]
		panel.set_muted(voice_on and _muted_by_role.get(role, false))
		if not voice_on:
			panel.set_speaking(false)
		# the judge can always speak; the gavel only sits on the other two
		panel.show_gavel(voice_on and is_judge and role != "JUDGE")

func _bang_gavel(role: String) -> void:
	var id: String = _id_by_role.get(role, "")
	if id != "":
		NetworkManager.send("GAVEL_MUTE", {"player_id": id, "muted": not _muted_by_role.get(role, false)})

func _process(_delta: float) -> void:
	if not VoiceChat.enabled:
		return
	for role in _panel_by_role:
		_panel_by_role[role].set_speaking(VoiceChat.is_speaking(_id_by_role.get(role, "")))
	if VoiceChat.muted:
		talk_btn.text = "Silenced by the judge"
	elif VoiceChat.talking:
		talk_btn.text = "Talking..."
	else:
		talk_btn.text = "Hold to Talk (V)"

func _exit_tree() -> void:
	VoiceChat.button_held = false

# --------------------------------------------------
# WITNESS PHASE
# --------------------------------------------------

func _refresh_witness_ui() -> void:
	if GameState.current_phase != "WITNESS":
		return
	_clear_children(call_buttons)

	var turn: String = GameState.witness_turn
	var side: String = ROLE_TITLE.get(turn, turn)
	var my_turn := GameState.role == turn

	# everyone can look at the list; only the side on turn can call from it
	var list_btn := Button.new()
	list_btn.text = "Call a Witness" if my_turn and not _called_this_turn else "Witness List"
	list_btn.pressed.connect(_open_witness_picker)
	call_buttons.add_child(list_btn)

	if my_turn and not _called_this_turn:
		witness_status.text = "Your call (%d of 3). Pick someone who will help you." % GameState.witness_round
	elif my_turn and witness_stand.visible:
		witness_status.text = "Ask %d more question%s." % [_questions_left, "" if _questions_left == 1 else "s"]
	elif my_turn:
		witness_status.text = "Your witness is done. Waiting for the judge to continue..."
	elif GameState.role == "JUDGE" and witness_stand.visible:
		witness_status.text = "%s is questioning the witness. Press Next when you've heard enough." % side
	elif GameState.role == "JUDGE":
		witness_status.text = "%s is choosing a witness. Press Next to move on." % side
	else:
		witness_status.text = "%s is calling a witness..." % side

## The witness list on a clipboard. Called witnesses are crossed off; the side on
## turn can call anyone still available.
func _open_witness_picker() -> void:
	var can_call := (GameState.current_phase == "WITNESS" and GameState.role == GameState.witness_turn
		and not _called_this_turn)
	picker_sub.text = (
		"Choose a witness to call. Their answers are fixed, so read the hints in your case file." if can_call
		else "Each side calls three. A witness can only be called once."
	)
	_clear_children(picker_grid)
	for w in GameState.witness_pool:
		var wid: String = str(w.get("id", ""))
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(0, 72)
		btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		btn.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		var caller: String = GameState.called_witnesses.get(wid, "")
		btn.text = "%s
%s" % [str(w.get("name", "")), str(w.get("description", ""))]
		if caller != "":
			btn.text = "%s
Called by the %s." % [str(w.get("name", "")), ROLE_TITLE.get(caller, caller).to_lower()]
		btn.disabled = not can_call or caller != ""
		btn.pressed.connect(func(): _call_witness(wid))
		picker_grid.add_child(btn)
	witness_picker.visible = true

func _call_witness(witness_id: String) -> void:
	NetworkManager.send("CALL_WITNESS", {"witness_id": witness_id})
	witness_picker.visible = false
	_clear_children(call_buttons)
	witness_status.text = "Calling witness..."

func _on_witness_called(p: Dictionary) -> void:
	var wname: String = p.get("name", "Witness")
	var role: String = p.get("role", "")
	GameState.called_witnesses[str(p.get("witness_id", ""))] = role
	witness_stand.visible = true
	witness_name.text = wname
	_questions_left = int(p.get("max_questions", 2))
	if GameState.role == role:
		_called_this_turn = true
	var side: String = ROLE_TITLE.get(role, role)
	_append_log("", "COURT", "%s calls %s to the stand. %s" % [side, wname, str(p.get("description", ""))])
	if witness_picker.visible:
		_open_witness_picker()   # refresh: that name is now taken

	_clear_children(question_buttons)

	# only the calling side gets to ask, and only some of the questions
	if GameState.role == role:
		for q in p.get("questions", []):
			var btn := Button.new()
			btn.text = str(q.get("text", ""))
			btn.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			var qid: String = str(q.get("id", ""))
			btn.set_meta("qid", qid)
			btn.pressed.connect(func(): _ask_witness(qid))
			question_buttons.add_child(btn)
	_refresh_witness_ui()

func _ask_witness(question_id: String) -> void:
	# one question in flight at a time; the response re-enables what's left
	for b in question_buttons.get_children():
		b.disabled = true
	NetworkManager.send("ASK_WITNESS", {"question_id": question_id})

func _on_witness_response(p: Dictionary) -> void:
	var side: String = ROLE_TITLE.get(p.get("role", ""), "")
	var hex: String = ROLE_COLOR.get(p.get("role", ""), "9ca3af")
	# question line shows as soon as it's its turn; the answer is typed out
	_log_write("[color=#%s][i]%s asks: %s[/i][/color]\n" % [hex, side, p.get("question_text", "")])
	var wname: String = str(p.get("witness_name", "Witness"))
	_log_type("[color=#%s][b]%s:[/b] " % [WITNESS_HEX, wname],
		str(p.get("response_text", "")).replace("[", ""),
		"[/color]\n[color=#2a2a3a]──────────────[/color]\n\n")
	_questions_left = int(p.get("remaining", 0))
	if GameState.role == p.get("role", ""):
		for q_btn in question_buttons.get_children():
			if q_btn.get_meta("qid") == str(p.get("question_id", "")):
				q_btn.set_meta("asked", true)
			q_btn.disabled = _questions_left == 0 or q_btn.get_meta("asked", false)
	_refresh_witness_ui()

# Everything written to the log goes through one queue, so a line that
# arrives while a witness answer is still being typed waits its turn
# instead of landing in the middle of the answer.
func _log_write(bbcode: String) -> void:
	_type_queue.append({"now": bbcode})
	if not _typing:
		_process_type_queue()

func _log_type(prefix: String, typed: String, suffix: String) -> void:
	_type_queue.append({"prefix": prefix, "typed": typed, "suffix": suffix})
	if not _typing:
		_process_type_queue()

func _process_type_queue() -> void:
	_typing = true
	while not _type_queue.is_empty():
		var e: Dictionary = _type_queue.pop_front()
		if e.has("now"):
			chat_log.append_text(e["now"])
			continue
		chat_log.append_text(e["prefix"])
		var typed: String = e["typed"]
		for i in typed.length():
			chat_log.append_text(typed[i])
			await get_tree().create_timer(0.014).timeout
		chat_log.append_text(e["suffix"])
	_typing = false

func _on_witness_dismissed(_p: Dictionary) -> void:
	witness_stand.visible = false
	_questions_left = 0
	_clear_children(question_buttons)
	_append_log("", "COURT", "The witness steps down.")
	_refresh_witness_ui()

func _clear_children(node: Node) -> void:
	for c in node.get_children():
		node.remove_child(c)
		c.queue_free()

# --------------------------------------------------
# CASE BRIEFING (reading time before the trial)
# --------------------------------------------------

func _show_briefing() -> void:
	var is_judge := GameState.role == "JUDGE"
	_fill_case_file(true)
	briefing_sub.text = (
		"Read the case file. Begin the trial once everyone has had a chance to read." if is_judge
		else "Read your case file carefully. The trial begins when the judge is ready."
	)
	begin_btn.visible = is_judge
	begin_btn.disabled = true
	close_file_btn.visible = false
	briefing_overlay.visible = true
	_run_briefing_countdown()

## The same clipboard, opened mid-trial from the Case Details button.
func _show_case_details() -> void:
	if GameState.case_payload.is_empty():
		return
	_fill_case_file()
	briefing_sub.text = "Your copy of the case file."
	briefing_countdown.text = ""
	begin_btn.visible = false
	close_file_btn.visible = true
	briefing_overlay.visible = true

func _load_map() -> void:
	var data = GameState.case_payload.get("map", {})
	var has_map: bool = data is Dictionary and not data.is_empty()
	map_btn.visible = has_map
	file_map_btn.visible = has_map
	if has_map:
		case_map.set_map(data)

func _show_map() -> void:
	if case_map.has_map():
		map_overlay.visible = true

## Rebuilds the case file's pages from the payload. Keeps the page you were
## on, so reopening the file mid-trial doesn't throw you back to page 1.
func _fill_case_file(from_start := false) -> void:
	briefing_title.text = str(GameState.case_payload.get("title", ""))
	_file_sections = _case_sections(GameState.case_payload)
	if from_start:
		_page = 0
	# pagination measures the real page, so it needs the overlay laid out
	if briefing_text.size.y < 60.0:
		await get_tree().process_frame
	_repaginate()

func _run_briefing_countdown() -> void:
	_briefing_token += 1
	var token := _briefing_token
	var is_judge := GameState.role == "JUDGE"
	var left := BRIEFING_MIN
	while left > 0:
		if token != _briefing_token or GameState.current_phase != "BRIEFING":
			return
		briefing_countdown.text = ("You can begin in %ds" if is_judge else "Reading time: %ds") % left
		await get_tree().create_timer(1.0).timeout
		left -= 1
	if token != _briefing_token or GameState.current_phase != "BRIEFING":
		return
	if is_judge:
		briefing_countdown.text = "Ready when you are."
		begin_btn.disabled = false
	else:
		briefing_countdown.text = "Waiting for the judge to begin the trial..."

func _on_begin_trial() -> void:
	begin_btn.disabled = true
	NetworkManager.send("ADVANCE_PHASE", {})

# --------------------------------------------------
# CASE FILE: short pages you flip through
# --------------------------------------------------
# The case data is split into sections (the case, timeline, scene, your
# private brief, the witness list). Each section starts on a fresh page and
# runs onto more pages if it doesn't fit; fitting is measured on the actual
# page, so it adapts to the window size.

const PAGE_TITLES := {
	"narrative": "Your Story", "alibi": "Your Alibi", "alternate_suspect": "Another Suspect",
	"witness_intel": "What You've Heard", "physical_scene": "At the Scene", "scene": "At the Scene",
	"timeline": "Timeline", "investigation": "The Investigation", "known_witnesses": "Known Witnesses",
}
const FIELD_LABELS := {"hint": "What you know", "weakness": "Weak spot", "claim": "Your story", "support": "Backing it up"}
const INK_SOFT_HEX := "7a6650"
const CONFIDENTIAL_HEX := "8c2e26"

var _file_sections: Array = []   # [{title, items: [bbcode], private}]
var _file_pages: Array = []      # [{title, body, private}]
var _page := 0
var _flipping := false

func _case_sections(payload: Dictionary) -> Array:
	var sections: Array = []
	var pub: Dictionary = payload.get("public_summary", {})
	var overview: Array = []
	for key in pub:
		var val = pub[key]
		if key == "witnesses":
			continue   # goes on the witness list page
		if val is Array:
			sections.append({"title": PAGE_TITLES.get(key, _pretty(key)), "items": _list_items(val, key == "timeline"),
				"gap": "\n" if key == "timeline" else "\n\n"})
		elif val is Dictionary:
			overview.append(_dict_block(_pretty(key), val))
		else:
			overview.append("%s %s" % [_lbl(_pretty(key) + ":"), str(val)])
	sections.push_front({"title": "The Case", "items": overview, "gap": "\n"})

	var priv: Dictionary = payload.get("private", {})
	for key in priv:
		var val = priv[key]
		var items: Array
		if val is Array:
			items = _list_items(val, false)
		elif val is Dictionary:
			items = []
			for k in val:
				items.append("%s %s" % [_lbl(FIELD_LABELS.get(k, _pretty(k)) + ":"), _plain(val[k])])
		else:
			items = [str(val)]
		sections.append({"title": PAGE_TITLES.get(key, _pretty(key)), "items": items, "private": true})

	if not GameState.witness_pool.is_empty():
		var items: Array = ["[color=#%s]%s[/color]" % [INK_SOFT_HEX, str(pub.get("witnesses",
			"Each side may call three witnesses, and nobody can be called twice.")) + "\n"]]
		for w in GameState.witness_pool:
			var caller: String = GameState.called_witnesses.get(str(w.get("id", "")), "")
			var note := "  [color=#%s](called by the %s)[/color]" % [INK_SOFT_HEX, ROLE_TITLE.get(caller, caller).to_lower()] if caller != "" else ""
			items.append("%s  %s%s" % [str(w.get("name", "")), _lbl(str(w.get("description", ""))), note])
		sections.append({"title": "Witness List", "items": items, "gap": "\n"})
	return sections

func _list_items(arr: Array, timeline: bool) -> Array:
	var out: Array = []
	for item in arr:
		var s := _plain(item)
		if timeline and " - " in s:
			var cut := s.find(" - ")
			out.append("%s  %s" % [_lbl(s.substr(0, cut)), s.substr(cut + 3)])
		else:
			out.append("- " + s)
	return out

func _dict_block(title: String, d: Dictionary) -> String:
	var lines: Array = [_lbl(title + ":")]
	for k in d:
		lines.append("   %s %s" % [_lbl(_pretty(k) + ":"), _plain(d[k])])
	return "\n".join(lines)

# labels are tinted, not bold: the pixel font has no bold face
func _lbl(text: String) -> String:
	return "[color=#%s]%s[/color]" % [INK_SOFT_HEX, text]

# a value as one line of text, whatever shape it is
func _plain(v) -> String:
	if v is Array:
		return "; ".join(v.map(func(x): return _plain(x)))
	if v is Dictionary:
		var parts: Array = []
		for k in v:
			parts.append("%s: %s" % [_pretty(k), _plain(v[k])])
		return "; ".join(parts)
	return str(v)

func _repaginate() -> void:
	var at_title := ""
	if _page < _file_pages.size():
		at_title = _file_pages[_page].title
	_file_pages = []
	for s in _file_sections:
		var cur: Array = []
		var first := true
		for item in s.items:
			if not cur.is_empty() and not _page_fits(s, cur + [item], first):
				_file_pages.append(_make_page(s, cur, first))
				cur = []
				first = false
			cur.append(item)
		if not cur.is_empty():
			_file_pages.append(_make_page(s, cur, first))
	# stay on the same page after a resize/refresh if it still exists
	_page = clampi(_page, 0, maxi(0, _file_pages.size() - 1))
	for i in _file_pages.size():
		if at_title != "" and _file_pages[i].title == at_title:
			_page = i
			break
	_render_page()

func _make_page(s: Dictionary, items: Array, first: bool) -> Dictionary:
	return {"title": s.title + ("" if first else " (cont.)"), "private": s.get("private", false),
		"body": s.get("gap", "\n\n").join(items)}

func _page_fits(s: Dictionary, items: Array, first: bool) -> bool:
	var h := briefing_text.size.y
	if h < 60.0:   # not laid out yet: fall back to a rough character budget
		return "\n\n".join(items).length() < 500
	_render_bbcode(_make_page(s, items, first))
	return briefing_text.get_content_height() <= h

func _render_bbcode(page: Dictionary) -> void:
	var head := ""
	if page.private:
		head = "[color=#%s]CONFIDENTIAL - YOUR EYES ONLY[/color]\n" % CONFIDENTIAL_HEX
	briefing_text.clear()
	briefing_text.append_text("%s[font_size=30]%s[/font_size]\n\n%s" % [head, page.title, page.body])

func _render_page() -> void:
	var n := _file_pages.size()
	if n == 0:
		briefing_text.clear()
		page_label.text = ""
		return
	_render_bbcode(_file_pages[_page])
	briefing_text.scroll_to_line(0)
	page_label.text = "Page %d of %d" % [_page + 1, n]
	prev_page_btn.disabled = _page == 0
	next_page_btn.disabled = _page == n - 1

func _flip_page(step: int) -> void:
	var to := clampi(_page + step, 0, _file_pages.size() - 1)
	if to == _page or _flipping:
		return
	_flipping = true
	var base_x := briefing_text.position.x
	var tw := create_tween().set_parallel()
	tw.tween_property(briefing_text, "modulate:a", 0.0, 0.1)
	tw.tween_property(briefing_text, "position:x", base_x - 40.0 * step, 0.1)
	await tw.finished
	_page = to
	_render_page()
	briefing_text.position.x = base_x + 40.0 * step
	tw = create_tween().set_parallel().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tw.tween_property(briefing_text, "modulate:a", 1.0, 0.14)
	tw.tween_property(briefing_text, "position:x", base_x, 0.14)
	await tw.finished
	_flipping = false

func _unhandled_input(event: InputEvent) -> void:
	if not briefing_overlay.visible or not (event is InputEventKey) or not event.pressed or event.echo:
		return
	match event.keycode:
		KEY_RIGHT, KEY_D, KEY_PAGEDOWN:
			_flip_page(1)
		KEY_LEFT, KEY_A, KEY_PAGEUP:
			_flip_page(-1)
		_:
			return
	get_viewport().set_input_as_handled()

# --------------------------------------------------
# FEEL: phase banner + case intro + typewriter
# --------------------------------------------------

func _show_banner(text: String) -> void:
	phase_banner.text = text
	phase_banner.visible = true
	phase_banner.modulate.a = 0.0
	var tw := create_tween()
	tw.tween_property(phase_banner, "modulate:a", 1.0, 0.25)
	tw.tween_interval(0.9)
	tw.tween_property(phase_banner, "modulate:a", 0.0, 0.4)
	tw.tween_callback(func(): phase_banner.visible = false)

func _play_intro() -> void:
	var cp: Dictionary = GameState.case_payload
	var defname := "the defendant"
	var defd = cp.get("public_summary", {}).get("defendant", {})
	if defd is Dictionary and defd.has("name"):
		defname = str(defd["name"])
	intro_vs.text = "THE PEOPLE   vs.   %s" % defname
	intro_title.text = ""
	intro_role.text = ""
	intro_overlay.modulate.a = 1.0
	intro_overlay.visible = true

	await _type_label(intro_title, str(cp.get("title", "")), 0.03)
	await get_tree().create_timer(0.4).timeout

	var role: String = GameState.role
	intro_role.text = ROLE_FULL.get(role, role)
	intro_role.add_theme_color_override("font_color", Color("#" + ROLE_COLOR.get(role, "ffffff")))

	await get_tree().create_timer(2.4).timeout
	var tw := create_tween()
	tw.tween_property(intro_overlay, "modulate:a", 0.0, 0.6)
	await tw.finished
	intro_overlay.visible = false

func _type_label(lbl: Label, full: String, speed := 0.03) -> void:
	lbl.text = ""
	for i in full.length():
		lbl.text += full[i]
		await get_tree().create_timer(speed).timeout

func _append_log(role: String, username: String, text: String) -> void:
	var hex: String = ROLE_COLOR.get(role, "9ca3af")
	var header := "[color=#%s][b][%s] %s:[/b][/color]" % [hex, role, username] if role else "[color=#9ca3af]%s[/color]" % username
	_log_write("%s\n%s\n[color=#2a2a3a]──────────────[/color]\n\n" % [header, text])

func _pulse(role: String) -> void:
	match role:
		"JUDGE":     judge_panel.pulse()
		"PROSECUTOR": prosecutor_panel.pulse()
		"DEFENDANT": defendant_panel.pulse()

# the pixel courtroom wins; the old painted background is the fallback
const BACKGROUNDS := ["res://assets/courtroom_bg.png", "res://assets/background.png"]

func _load_background() -> void:
	for path in BACKGROUNDS:
		if ResourceLoader.exists(path):
			background.texture = load(path)
			return

func _show_questions() -> void:
	if GameState.questions_pool.is_empty():
		return
	var dialog := AcceptDialog.new()
	dialog.title = "Suggested Questions for the Defendant"
	dialog.min_size = Vector2i(500, 340)
	var rtl := RichTextLabel.new()
	rtl.bbcode_enabled = true
	rtl.custom_minimum_size = Vector2(476, 280)
	rtl.size_flags_vertical = Control.SIZE_EXPAND_FILL
	for q in GameState.questions_pool:
		rtl.append_text("• %s\n\n" % q)
	dialog.add_child(rtl)
	add_child(dialog)
	dialog.popup_centered()
	dialog.confirmed.connect(dialog.queue_free)

# "time_window" -> "Time Window"
func _pretty(key) -> String:
	return str(key).replace("_", " ").capitalize()

func _style_panel(panel: PanelContainer) -> void:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.04, 0.04, 0.08, 0.88)
	s.border_color = Color(0.2, 0.2, 0.35, 1.0)
	s.border_width_left = 1
	s.border_width_right = 1
	s.border_width_top = 1
	s.border_width_bottom = 1
	s.corner_radius_top_left = 6
	s.corner_radius_top_right = 6
	s.corner_radius_bottom_left = 6
	s.corner_radius_bottom_right = 6
	panel.add_theme_stylebox_override("panel", s)
