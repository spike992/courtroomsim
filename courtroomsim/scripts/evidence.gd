extends Control

@onready var role_label: Label = $MarginContainer/VBoxContainer/RoleLabel
@onready var input_area: VBoxContainer = $MarginContainer/VBoxContainer/InputArea
@onready var input: TextEdit = $MarginContainer/VBoxContainer/InputArea/Input
@onready var submit_btn: Button = $MarginContainer/VBoxContainer/InputArea/SubmitBtn
@onready var status_label: Label = $MarginContainer/VBoxContainer/StatusLabel
@onready var msg_log: RichTextLabel = $MarginContainer/VBoxContainer/Log
@onready var advance_btn: Button = $MarginContainer/VBoxContainer/AdvanceBtn

const ROLE_COLOR := {
	"JUDGE": "3b82f6", "PROSECUTOR": "ef4444", "DEFENDANT": "22c55e"
}
const ROLE_HINT := {
	"PROSECUTOR": "Present your evidence against the defendant.",
	"DEFENDANT": "Present your alibi and counter-evidence.",
	"JUDGE": "Review the evidence. You cannot submit.",
}

func _ready() -> void:
	NetworkManager.message_received.connect(_on_message)
	submit_btn.pressed.connect(_on_submit)
	advance_btn.pressed.connect(func(): NetworkManager.send("ADVANCE_PHASE", {}))

	var role := GameState.role
	role_label.text = "[%s] — %s" % [role, ROLE_HINT.get(role, "")]
	role_label.add_theme_color_override("font_color", Color("#" + ROLE_COLOR.get(role, "ffffff")))

	input_area.visible = (role != "JUDGE")
	advance_btn.visible = (role == "JUDGE")

func _on_submit() -> void:
	var text := input.text.strip_edges()
	if text.is_empty():
		return
	NetworkManager.send("SUBMIT_EVIDENCE", {"text": text})
	input.text = ""

func _on_message(msg: Dictionary) -> void:
	match msg.get("type", ""):
		"EVIDENCE_REVEALED":
			var p: Dictionary = msg.get("payload", {})
			GameState.evidence.append(p)
			_append_log(p.get("role", ""), p.get("username", ""), p.get("text", ""))

func _append_log(role: String, username: String, text: String) -> void:
	var hex: String = ROLE_COLOR.get(role, "ffffff")
	msg_log.append_text("[color=#%s][b][%s] %s:[/b][/color]\n%s\n[color=#374151]──────────────────[/color]\n\n" % [hex, role, username, text])
