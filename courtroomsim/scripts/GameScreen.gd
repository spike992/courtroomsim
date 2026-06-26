extends Control

@onready var background: TextureRect         = $Background
@onready var judge_panel: CharacterPanel    = $JudgePanel
@onready var defendant_panel: CharacterPanel = $DefendantPanel
@onready var plaintiff_panel: CharacterPanel = $PlaintiffPanel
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

const ROLE_COLOR := {
	"JUDGE": "3b82f6", "PLAINTIFF": "ef4444", "DEFENDANT": "22c55e"
}

func _ready() -> void:
	_load_background()
	judge_panel.setup("JUDGE",     GameState.players_by_role.get("JUDGE", "—"))
	defendant_panel.setup("DEFENDANT", GameState.players_by_role.get("DEFENDANT", "—"))
	plaintiff_panel.setup("PLAINTIFF", GameState.players_by_role.get("PLAINTIFF", "—"))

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

	match phase:
		"OPENING":
			input_area.visible  = not is_judge
			submit_btn.text     = "Submit Opening"
		"EVIDENCE":
			input_area.visible  = not is_judge
			advance_btn.visible = is_judge
			submit_btn.text     = "Submit Evidence"
		"DEBATE":
			input_area.visible    = true
			advance_btn.visible   = is_judge
			questions_btn.visible = is_judge and not GameState.questions_pool.is_empty()
			submit_btn.text       = "Ask Question" if is_judge else "Post Argument"
		"VERDICT":
			verdict_area.visible = is_judge
			if not is_judge:
				_append_log("", "COURT", "Waiting for the judge to deliver a verdict...")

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

func _append_log(role: String, username: String, text: String) -> void:
	var hex: String = ROLE_COLOR.get(role, "9ca3af")
	var header := "[color=#%s][b][%s] %s:[/b][/color]" % [hex, role, username] if role else "[color=#9ca3af]%s[/color]" % username
	chat_log.append_text("%s\n%s\n[color=#2a2a3a]──────────────[/color]\n\n" % [header, text])

func _pulse(role: String) -> void:
	match role:
		"JUDGE":     judge_panel.pulse()
		"PLAINTIFF": plaintiff_panel.pulse()
		"DEFENDANT": defendant_panel.pulse()

func _load_background() -> void:
	for ext in ["png", "jpg", "jpeg", "webp"]:
		var path := "res://assets/background.%s" % ext
		if ResourceLoader.exists(path):
			background.texture = load(path)
			return

func _show_case_details() -> void:
	if GameState.case_payload.is_empty():
		return
	var dialog := AcceptDialog.new()
	dialog.title = GameState.case_payload.get("title", "Case Details")
	dialog.min_size = Vector2i(520, 440)
	var rtl := RichTextLabel.new()
	rtl.bbcode_enabled = true
	rtl.custom_minimum_size = Vector2(496, 380)
	rtl.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_populate_case_rtl(rtl, GameState.case_payload)
	dialog.add_child(rtl)
	add_child(dialog)
	dialog.popup_centered()
	dialog.confirmed.connect(dialog.queue_free)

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

func _populate_case_rtl(rtl: RichTextLabel, payload: Dictionary) -> void:
	var public_s: Dictionary = payload.get("public_summary", {})
	rtl.append_text("[b]PUBLIC SUMMARY[/b]\n")
	for key in public_s:
		var val = public_s[key]
		if val is Dictionary or val is Array:
			rtl.append_text("  [b]%s:[/b]\n%s" % [key, _fmt_nested(val, 2)])
		else:
			rtl.append_text("  [b]%s:[/b] %s\n" % [key, str(val)])
	var priv = payload.get("private", {})
	if not priv.is_empty():
		rtl.append_text("\n[b]YOUR PRIVATE INFO[/b]\n")
		for key in priv:
			var val = priv[key]
			if val is Dictionary or val is Array:
				rtl.append_text("  [b]%s:[/b]\n%s" % [key, _fmt_nested(val, 2)])
			else:
				rtl.append_text("  [b]%s:[/b] %s\n" % [key, str(val)])

func _fmt_nested(obj, indent: int) -> String:
	var pad := "  ".repeat(indent)
	var out := ""
	if obj is Dictionary:
		for key in obj:
			var val = obj[key]
			if val is Dictionary or val is Array:
				out += "%s[b]%s:[/b]\n%s" % [pad, key, _fmt_nested(val, indent + 1)]
			else:
				out += "%s- %s: %s\n" % [pad, key, str(val)]
	elif obj is Array:
		for item in obj:
			if item is Dictionary or item is Array:
				out += _fmt_nested(item, indent)
			else:
				out += "%s- %s\n" % [pad, str(item)]
	return out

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
