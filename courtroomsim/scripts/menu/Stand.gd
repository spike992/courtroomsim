class_name Stand
extends Node2D
## The wooden file stand on the left of the bench. `title` is stamped in gold on
## the leather (Play); the main menu's files cover it.

const TITLE_Y := 10.0
const GOLD := Color8(214, 165, 74)

@export var title := ""

func _ready() -> void:
	var body := ArtSprite.new("file_stand")
	var shadow := body.as_shadow()
	shadow.at = Vector2(4, 6)
	add_child(shadow)
	add_child(body)
	if title == "":
		return
	for layer in [[1.0, Color8(28, 48, 38)], [0.0, GOLD]]:      # pressed into the leather
		var l := Label.new()
		l.text = title
		l.position = Vector2(0, TITLE_Y + layer[0]) * MenuFeel.ART
		l.size.x = body.frame_size().x * MenuFeel.ART
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.add_theme_font_size_override("font_size", 60)
		l.add_theme_color_override("font_color", layer[1])
		add_child(l)
