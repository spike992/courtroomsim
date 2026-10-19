extends Control

@onready var role_label: Label = $MarginContainer/VBoxContainer/RoleLabel
@onready var note_label: Label = $MarginContainer/VBoxContainer/NoteLabel
@onready var input: TextEdit = $MarginContainer/VBoxContainer/Input
@onready var guilty_btn: Button = $MarginContainer/VBoxContainer/BtnRow/GuiltyBtn
@onready var not_guilty_btn: Button = $MarginContainer/VBoxContainer/BtnRow/NotGuiltyBtn
@onready var status_label: Label = $MarginContainer/VBoxContainer/StatusLabel

const ROLE_COLOR := {
	"JUDGE": "3b82f6", "PROSECUTOR": "ef4444", "DEFENDANT": "22c55e"
}

func _ready() -> void:
	guilty_btn.pressed.connect(func(): _submit("GUILTY"))
	not_guilty_btn.pressed.connect(func(): _submit("NOT_GUILTY"))

	var role := GameState.role
	role_label.text = role
	role_label.add_theme_color_override("font_color", Color("#" + ROLE_COLOR.get(role, "ffffff")))

	var is_judge := (role == "JUDGE")
	input.editable = is_judge
	guilty_btn.disabled = not is_judge
	not_guilty_btn.disabled = not is_judge

	if not is_judge:
		note_label.text = "Waiting for the judge to deliver the verdict..."
		guilty_btn.add_theme_color_override("font_color", Color(0.4, 0.4, 0.4))
		not_guilty_btn.add_theme_color_override("font_color", Color(0.4, 0.4, 0.4))
	
	# style the buttons
	guilty_btn.add_theme_color_override("font_color", Color("#ef4444"))
	not_guilty_btn.add_theme_color_override("font_color", Color("#22c55e"))

func _submit(verdict: String) -> void:
	var explanation := input.text.strip_edges()
	NetworkManager.send("SUBMIT_VERDICT", {"verdict": verdict, "explanation": explanation})
	guilty_btn.disabled = true
	not_guilty_btn.disabled = true
	status_label.text = "Verdict submitted: %s" % verdict
