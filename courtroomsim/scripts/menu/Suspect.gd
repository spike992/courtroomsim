class_name Suspect
extends DeskItem
## One character preset in the line-up photo. Twice the art-pixel size, like
## everything else in that photo.

const ZOOM := 2.0
const SPACE := Vector2(52, 102)       # one place in the line-up, art px

var chosen := false:
	set(v):
		chosen = v
		_light()

var _tex: Texture2D

## `feet` = where the middle of the feet goes on the photo, art px.
func _init(preset: int, feet: Vector2) -> void:
	super()
	_tex = Characters.texture_for(preset)
	var tall := (_tex.get_size() if _tex else Vector2.ZERO) * ZOOM
	at = feet - Vector2(tall.x / 2.0, tall.y)
	grip = Rect2((tall.x - SPACE.x) / 2.0, tall.y - SPACE.y, SPACE.x, SPACE.y)
	slide = Vector2(0, -4)

func _ready() -> void:
	super()
	for s in [body, _shadow]:             # the shadow falls on the wall behind
		s.texture = _tex
		s.scale = Vector2.ONE * MenuFeel.ART * ZOOM
	focus_entered.connect(_light)
	focus_exited.connect(_light)
	_light()

func _light() -> void:
	if body:
		body.modulate = Color.WHITE if chosen or has_focus() else MenuFeel.DIMMED
