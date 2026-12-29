class_name ArtSprite
extends Sprite2D
## A picture from assets/menu, always on the art-pixel grid: set `at` (art
## pixels, fractions are fine) and it lands on whole art pixels.
## Frames of an animation sit side by side in the PNG.

@export var art := "":
	set(v):
		art = v
		if v != "":
			texture = MenuFeel.art(v)

@export var at := Vector2.ZERO:
	set(v):
		at = v
		position = v.round() * MenuFeel.ART

func _init(art_name := "", frames := 1) -> void:
	centered = false
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	scale = Vector2(MenuFeel.ART, MenuFeel.ART)
	hframes = frames
	art = art_name

## Size of one frame in art pixels.
func frame_size() -> Vector2:
	return texture.get_size() / Vector2(hframes, 1) if texture else Vector2.ZERO

## The same picture as a flat shadow.
func as_shadow() -> ArtSprite:
	var s := ArtSprite.new("", hframes)
	s.texture = texture
	s.modulate = MenuFeel.SHADOW_COLOR
	return s
