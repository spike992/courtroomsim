class_name Plaque
extends Node2D
## The brass title plaque on its two chains. The "i" is a hand with crossed fingers.

const PLATE_AT := Vector2(181, 64)
const HAND_AT := Vector2(288, 57)
const CHAINS := [212, 320]
const CHAIN_END := 66
const CHAIN_LENGTH := 240       # long enough for tall windows and the drop

var _plate: ArtSprite
var _shade: ArtSprite
var _glint: ArtSprite
var _hand: ArtSprite
var _drop: Tween

func _ready() -> void:
	for x in CHAINS:
		var c := ArtSprite.new("plaque_chain")
		c.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		c.region_enabled = true
		c.region_rect = Rect2(0, 0, c.texture.get_width(), CHAIN_LENGTH)
		c.at = Vector2(x, CHAIN_END - CHAIN_LENGTH)
		add_child(c)
	_plate = ArtSprite.new("plaque")
	_shade = _plate.as_shadow()
	_shade.at = PLATE_AT + Vector2(4, 5)
	_plate.at = PLATE_AT
	_plate.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
	add_child(_shade)
	add_child(_plate)
	_glint = ArtSprite.new("plaque_glint")
	_glint.scale = Vector2.ONE
	_glint.visible = false
	_plate.add_child(_glint)
	_hand = ArtSprite.new("crossed_fingers", 2)
	_hand.at = HAND_AT
	add_child(_hand)

## Height above its resting place, art px.
func lift(px: float) -> void:
	position.y = -roundf(px) * MenuFeel.ART

## Falls from above the screen until the chains catch it.
func drop() -> void:
	lift(130)
	_drop = create_tween()
	_drop.tween_method(lift, 130.0, -4.0, MenuFeel.INTRO_PLAQUE).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_drop.tween_callback(Desk.play.bind("plaque_drop"))
	_drop.tween_method(lift, -4.0, 3.0, 0.08).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_drop.tween_method(lift, 3.0, -1.0, 0.08).set_trans(Tween.TRANS_SINE)
	_drop.tween_method(lift, -1.0, 0.0, 0.07)
	_drop.tween_callback(glint)

func settle(from := 0.0) -> void:
	if _drop:
		_drop.kill()
	lift(from)
	if from != 0.0:
		_drop = create_tween()
		_drop.tween_method(lift, from, 0.0, MenuFeel.INTRO_SHORT).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)

## A streak of light crosses the brass.
func glint() -> void:
	if _glint.visible:
		return
	_glint.visible = true
	var w := _glint.frame_size().x
	var tw := create_tween()
	tw.tween_method(func(x: float): _glint.position.x = roundf(x), -w, _plate.frame_size().x, MenuFeel.GLINT_TIME)
	tw.tween_callback(func(): _glint.visible = false)

## The crossed fingers squirm for a moment.
func twitch() -> void:
	var tw := create_tween()
	for i in 2:
		tw.tween_callback(func(): _hand.frame = 1)
		tw.tween_interval(0.11)
		tw.tween_callback(func(): _hand.frame = 0)
		tw.tween_interval(0.09)
