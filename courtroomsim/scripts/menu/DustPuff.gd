class_name DustPuff
extends ArtSprite
## A small cloud of dust under an impact. Plays once and removes itself.

const FRAMES := 6

var _t := 0.0

## Spawns a puff whose ground line is centred on `spot` (art px in the parent).
static func spawn(parent: Node, spot: Vector2, layer := 0) -> void:
	var d := DustPuff.new("dust_puff", FRAMES)
	d.at = spot - Vector2(d.frame_size().x / 2.0, d.frame_size().y - 4)
	d.z_index = layer
	parent.add_child(d)

func _process(delta: float) -> void:
	_t += delta
	var f := int(_t / MenuFeel.DUST_FRAME)
	if f >= FRAMES:
		queue_free()
	else:
		frame = f
