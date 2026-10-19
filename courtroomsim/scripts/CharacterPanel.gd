class_name CharacterPanel
extends PanelContainer

@onready var sprite_rect: ColorRect = $VBoxContainer/SpriteRect
@onready var sprite_texture: TextureRect = $VBoxContainer/SpriteRect/SpriteTexture
@onready var role_label: Label = $VBoxContainer/RoleLabel
@onready var name_label: Label = $VBoxContainer/NameLabel

const ROLE_COLOR := {
	"JUDGE":     Color("#3b82f6"),
	"PROSECUTOR": Color("#ef4444"),
	"DEFENDANT": Color("#22c55e"),
}

var _role: String = ""

func setup(role: String, username: String = "—") -> void:
	_role = role
	var color: Color = ROLE_COLOR.get(role, Color(0.3, 0.3, 0.3))
	sprite_rect.color = Color(color.darkened(0.5), 0.35)
	role_label.text = role
	role_label.add_theme_color_override("font_color", color)
	name_label.text = username
	_apply_transparent()
	_try_load_sprite()

func _apply_transparent() -> void:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0, 0, 0, 0)
	s.draw_center = false
	add_theme_stylebox_override("panel", s)

func set_username(username: String) -> void:
	name_label.text = username

func get_username() -> String:
	return name_label.text

func set_texture(texture: Texture2D) -> void:
	sprite_texture.texture = texture
	sprite_rect.color = Color(0, 0, 0, 0) if texture else Color(ROLE_COLOR.get(_role, Color(0.3, 0.3, 0.3)).darkened(0.5), 0.35)

func _try_load_sprite() -> void:
	for ext in ["png", "jpg", "jpeg", "webp"]:
		var path := "res://assets/characters/%s.%s" % [_role.to_lower(), ext]
		if ResourceLoader.exists(path):
			set_texture(load(path))
			return

func pulse() -> void:
	var tween := create_tween()
	tween.tween_property(self, "modulate", Color(1.6, 1.6, 1.6), 0.08)
	tween.tween_property(self, "modulate", Color.WHITE, 0.35)

func set_active(on: bool) -> void:
	var color: Color = ROLE_COLOR.get(_role, Color.WHITE)
	_apply_border(color if on else color.darkened(0.2))

func _apply_border(color: Color) -> void:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.08, 0.08, 0.12)
	s.border_color = color
	s.border_width_left = 2
	s.border_width_right = 2
	s.border_width_top = 2
	s.border_width_bottom = 2
	s.corner_radius_top_left = 4
	s.corner_radius_top_right = 4
	s.corner_radius_bottom_left = 4
	s.corner_radius_bottom_right = 4
	add_theme_stylebox_override("panel", s)
