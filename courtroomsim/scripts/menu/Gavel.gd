class_name Gavel
extends Node2D
## The gavel in a gloved hand, next to its sound block.

signal hit

enum { REST, TAP, RAISED, HIGH, DRAWN_BACK, SWING, HIT, BOUNCE }

const GAVEL_AT := Vector2(288, 118)
const BLOCK_AT := Vector2(294, 186)

var _gavel: ArtSprite
var _block: ArtSprite
var _tw: Tween
var _busy := false          # swinging: nothing else may move it

func _ready() -> void:
	_block = ArtSprite.new("gavel_block", 2)
	_block.at = BLOCK_AT
	add_child(_block)
	_gavel = ArtSprite.new("gavel", 8)
	_gavel.at = GAVEL_AT
	add_child(_gavel)

## Distance below its resting place, art px (for the entrance).
func sink(px: float) -> void:
	position.y = roundf(px) * MenuFeel.ART

# plays [frame, seconds] pairs
func _play(steps: Array) -> void:
	if _tw:
		_tw.kill()
	_tw = create_tween()
	for s in steps:
		_tw.tween_callback(func(): _gavel.frame = s[0])
		_tw.tween_interval(s[1])

## Hovering Play: the hand gets ready.
func ready_up(up: bool) -> void:
	if not _busy:
		_play([[RAISED, 0.05], [HIGH, 0.07], [RAISED, 0.0]] if up else [[RAISED, 0.03], [REST, 0.0]])

## Idle: a bored finger drums on the handle.
func tap() -> void:
	if not _busy and _gavel.frame == REST:
		_play([[TAP, 0.09], [REST, 0.08], [TAP, 0.09], [REST, 0.16], [TAP, 0.09], [REST, 0.0]])

func swing() -> void:
	_busy = true
	var t := MenuFeel.IMPACT_AT
	_play([[HIGH, t * 0.2], [DRAWN_BACK, t * 0.5], [SWING, t * 0.3]])
	_tw.tween_callback(func():
		_gavel.frame = HIT
		_block.frame = 1
		DustPuff.spawn(self, BLOCK_AT + Vector2(_block.frame_size().x / 2.0, _block.frame_size().y - 3))
		hit.emit())
	_tw.tween_interval(0.07)
	_tw.tween_callback(func():
		_gavel.frame = BOUNCE
		_block.frame = 0)
	_tw.tween_interval(0.09)
	_tw.tween_callback(func(): _gavel.frame = REST)
