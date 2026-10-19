extends Control

@onready var verdict_label: RichTextLabel = $MarginContainer/VBoxContainer/VerdictLabel
@onready var truth_label: RichTextLabel = $MarginContainer/VBoxContainer/TruthLabel
@onready var summary_log: RichTextLabel = $MarginContainer/VBoxContainer/SummaryLog
@onready var back_btn: Button = $MarginContainer/VBoxContainer/BackBtn

const ROLE_COLOR := {
	"JUDGE": "3b82f6", "PROSECUTOR": "ef4444", "DEFENDANT": "22c55e"
}

func _ready() -> void:
	back_btn.pressed.connect(_on_back)
	_populate(GameState.game_result)

func _populate(p: Dictionary) -> void:
	var verdict: String = p.get("verdict", "")
	var verdict_color := "#ef4444" if verdict == "GUILTY" else "#22c55e"
	verdict_label.append_text("Verdict: [color=%s][b]%s[/b][/color]" % [verdict_color, verdict])
	var explanation: String = p.get("explanation", "")
	if explanation:
		verdict_label.append_text("\n[color=#d1d5db]%s[/color]" % explanation)

	var judge_correct: bool = p.get("judge_correct", false)
	var truth: String = p.get("truth", "")
	var truth_expl: String = p.get("truth_explanation", "")
	var correct_color := "#22c55e" if judge_correct else "#ef4444"
	var correct_text := "CORRECT" if judge_correct else "WRONG"
	truth_label.append_text("Judge was [color=%s][b]%s[/b][/color]" % [correct_color, correct_text])
	if not judge_correct:
		truth_label.append_text("  —  actual truth: [color=#9ca3af]%s[/color]" % truth)
	if truth_expl:
		truth_label.append_text("\n[color=#9ca3af]%s[/color]" % truth_expl)

	var openings: Dictionary = p.get("openings", GameState.openings)
	if not openings.is_empty():
		summary_log.append_text("[b]Opening Statements:[/b]\n")
		for role in openings:
			var hex: String = ROLE_COLOR.get(role, "ffffff")
			summary_log.append_text("[color=#%s][b][%s]:[/b][/color] %s\n\n" % [hex, role, openings[role]])

	var evidence: Array = p.get("evidence", GameState.evidence)
	if not evidence.is_empty():
		summary_log.append_text("[b]Evidence Submitted:[/b]\n")
		for e in evidence:
			var hex: String = ROLE_COLOR.get(e.get("role", ""), "ffffff")
			summary_log.append_text("[color=#%s][b][%s] %s:[/b][/color] %s\n\n" % [hex, e.get("role", ""), e.get("username", ""), e.get("text", "")])

func _on_back() -> void:
	# keep role, is_host, players_by_role — server still has the room state
	# so players can immediately start a rematch with same roles
	GameState.current_phase = ""
	GameState.case_payload = {}
	GameState.case_id = ""
	GameState.questions_pool = []
	GameState.openings = {}
	GameState.evidence = []
	GameState.game_result = {}
	get_tree().change_scene_to_file("res://scenes/lobby.tscn")
