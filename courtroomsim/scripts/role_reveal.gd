extends Control

@onready var role_label: Label = $VBoxContainer/RoleLabel
@onready var sub_label: Label = $VBoxContainer/SubLabel

const ROLE_TEXT := {
	"JUDGE":     "YOU ARE THE JUDGE",
	"PROSECUTOR": "YOU ARE THE PROSECUTOR",
	"DEFENDANT": "YOU ARE THE DEFENDANT",
}
const ROLE_COLOR := {
	"JUDGE":     Color(0.23, 0.51, 0.96),
	"PROSECUTOR": Color(0.94, 0.27, 0.27),
	"DEFENDANT": Color(0.13, 0.77, 0.33),
}

func _ready() -> void:
	var role := GameState.role
	var color: Color = ROLE_COLOR.get(role, Color.WHITE)

	role_label.text = ROLE_TEXT.get(role, role)
	role_label.add_theme_color_override("font_color", color)
	role_label.add_theme_font_size_override("font_size", 48)

	sub_label.add_theme_color_override("font_color", Color(0.7, 0.7, 0.7))
	sub_label.add_theme_font_size_override("font_size", 18)

	# fade in
	modulate.a = 0.0
	var tween := create_tween()
	tween.tween_property(self, "modulate:a", 1.0, 0.6)
