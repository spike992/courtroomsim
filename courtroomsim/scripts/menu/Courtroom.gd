class_name Courtroom
extends Node2D
## The dark courtroom behind the bench: the game's own background, a beam of
## light from the window and dust drifting in it. Shifts slightly with the
## mouse, always by whole art pixels. Dust and light carry on from one desk
## screen to the next, so the room never seems to restart.

const BG := "res://assets/courtroom_bg.png"
const MARGIN := 4                          # extra art px outside the screen, for the shake
const BEAM_AT := Vector2(120, 14)          # top left of light_shaft.png on the background
const BEAM_TOP := Vector2(186, 0)          # middle of the beam inside that picture
const BEAM_END := Vector2(46, 150)

@export var bg_shift := 76.0               # moves the picture so the window stays visible

var _bg: Sprite2D
var _beam: ArtSprite
var _motes: Node2D
var _mote_tex: Texture2D
var _origin := 0.0                         # left edge of the 384 px stage (art px)
static var _dust: Array[Dictionary] = []
static var _look := 0.0                    # smoothed parallax, art px
static var _t := 0.0

func _ready() -> void:
	_bg = Sprite2D.new()
	_bg.texture = load(BG)
	_bg.centered = false
	_bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_bg.texture_repeat = CanvasItem.TEXTURE_REPEAT_MIRROR   # wide screens see it continue
	_bg.region_enabled = true
	_bg.scale = Vector2(MenuFeel.ART, MenuFeel.ART)
	_bg.position = Vector2(-MARGIN, -MARGIN) * MenuFeel.ART
	_bg.modulate = MenuFeel.COURTROOM_TINT
	add_child(_bg)
	_beam = ArtSprite.new("light_shaft")
	add_child(_beam)
	_mote_tex = MenuFeel.art("dust_mote")
	_motes = Node2D.new()
	_motes.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_motes.draw.connect(_draw_dust)
	add_child(_motes)
	while _dust.size() < MenuFeel.DUST_MOTES:
		_dust.append({
			"along": randf(),                       # position down the beam, 0..1
			"across": randf_range(-24.0, 24.0),
			"fall": randf_range(0.012, 0.035),      # beam lengths per second
			"sway": randf_range(3.0, 8.0),
			"pace": randf_range(0.15, 0.45),
			"phase": randf() * TAU,
			"size": [0, 0, 0, 1, 1, 2].pick_random(),
		})

## `view` = size of the screen, `origin` = left edge of the stage (both art px).
func fit(view: Vector2, origin: float) -> void:
	_origin = origin
	_bg.region_rect.size = (view + Vector2(MARGIN, MARGIN) * 2.0).ceil()
	_place()

func _process(delta: float) -> void:
	_t += delta
	var view := get_viewport_rect().size
	var mouse := clampf(get_viewport().get_mouse_position().x / view.x * 2.0 - 1.0, -1.0, 1.0)
	_look = lerpf(_look, -mouse * MenuFeel.PARALLAX, 1.0 - exp(-4.0 * delta))
	_place()

func _place() -> void:
	var left := _origin + bg_shift + roundf(_look)      # where the picture starts on screen
	_bg.region_rect.position = Vector2(-left - MARGIN, -MARGIN)
	_beam.at = Vector2(left, 0) + BEAM_AT
	_motes.queue_redraw()

func _draw_dust() -> void:
	if _mote_tex == null:
		return
	var left := _origin + bg_shift + roundf(_look * 1.6)   # nearer than the wall
	var px := _mote_tex.get_height()
	for m in _dust:
		var along := fposmod(m.along + _t * m.fall, 1.0)
		var across: float = m.across + sin(_t * m.pace + m.phase) * m.sway
		var spot := (Vector2(left, 0) + BEAM_AT + BEAM_TOP.lerp(BEAM_END, along) + Vector2(across, 0)).round()
		# bright inside the beam, faint outside; fades at both ends of the trip
		var light := 0.95 if absf(across) < 15.0 else 0.28
		light *= clampf(minf(along, 1.0 - along) * 8.0, 0.0, 1.0)
		_motes.draw_texture_rect_region(_mote_tex, Rect2(spot * MenuFeel.ART, Vector2(px, px) * MenuFeel.ART),
			Rect2(m.size * px, 0, px, px), Color(1, 1, 1, snappedf(light, 0.2)))
