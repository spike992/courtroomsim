class_name PaperSheet
extends Control
## A sheet of paper lying on the bench: put text, fields and buttons on it, move
## it as a whole with `fly`, stamp it.

const RED := Color8(158, 43, 47)

@export var art := ""
@export var at := Vector2.ZERO:           # top left on the stage, art px
	set(v):
		at = v
		_place()

var fly := Vector2.ZERO:                  # away from its place, art px
	set(v):
		fly = v
		_place()

var shadow_at := Vector2(4, 6)            # smaller for paper that hangs on something

var _paper: ArtSprite
var _ink: ArtSprite
var _tw: Tween

func _init(art_name := "", spot := Vector2.ZERO, sheet_frames := 1) -> void:
	art = art_name
	at = spot
	_paper = ArtSprite.new("", sheet_frames)
	mouse_filter = Control.MOUSE_FILTER_STOP      # what lies under it is out of reach

func _ready() -> void:
	_paper.art = art
	size = _paper.frame_size() * MenuFeel.ART
	var shadow := _paper.as_shadow()
	shadow.at = shadow_at
	add_child(shadow)
	add_child(_paper)
	move_child(shadow, 0)
	move_child(_paper, 1)
	_place()

func _place() -> void:
	position = (at + fly).round() * MenuFeel.ART

func show_frame(i: int) -> void:
	_paper.frame = i

## Words on the paper; `page` = a Control to put them on instead of the sheet itself.
func write(text: String, spot: Vector2, font_size := 30, color := CaseFile.INK, page: Control = null) -> Label:
	var l := Label.new()
	l.text = text
	l.position = spot * MenuFeel.ART
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", color)
	(page if page else self).add_child(l)
	return l

## Slides from `from` to `to` (offsets, art px).
func slide(from: Vector2, to: Vector2, seconds: float, how := Tween.EASE_OUT) -> Tween:
	if _tw:
		_tw.kill()
	fly = from
	_tw = create_tween()
	_tw.tween_property(self, "fly", to, seconds).set_trans(Tween.TRANS_QUAD).set_ease(how)
	return _tw

## Something is missing: the paper shakes its head.
func refuse() -> void:
	Desk.play("press", 0.8)
	if _tw:
		_tw.kill()
	_tw = create_tween()
	for x in [-4, 4, -3, 2, 0]:
		_tw.tween_callback(func(): fly = Vector2(x, 0))
		_tw.tween_interval(0.045)

## Stamps `ink` on the paper, its top left at `spot` (art px).
func stamp(ink: String, spot: Vector2, on_hit := Callable()) -> void:
	wipe()
	# cut off by the shape of the paper: ink can't land next to it
	var clip := ArtSprite.new(art, _paper.hframes)
	clip.frame = _paper.frame
	clip.clip_children = CanvasItem.CLIP_CHILDREN_ONLY
	add_child(clip)
	_ink = clip
	var mark := ArtSprite.new(ink)
	mark.scale = Vector2.ONE
	mark.position = spot
	mark.visible = false
	clip.add_child(mark)
	var id := mark.get_instance_id()              # wiped off before the stamp lands? then there's no mark
	Stamp.slam(self, spot + mark.frame_size() / 2.0, func():
		var landed := instance_from_id(id) as ArtSprite
		if landed:
			landed.visible = true
		if on_hit.is_valid():
			on_hit.call())

## Takes the stamped ink off again.
func wipe() -> void:
	if is_instance_valid(_ink):
		_ink.queue_free()
	_ink = null

## Turns a scroll bar into a strip of ink down the edge of the paper, moving by
## whole rows of `row` art px.
static func ink_bar(bar: VScrollBar, row: float) -> void:
	bar.step = row * MenuFeel.ART
	bar.custom_minimum_size.x = 5 * MenuFeel.ART
	for s in [["scroll", Color8(207, 194, 163)], ["scroll_focus", Color8(207, 194, 163)], ["grabber", Color8(122, 88, 58)],
			["grabber_highlight", Color8(158, 43, 47)], ["grabber_pressed", Color8(110, 28, 34)]]:
		var box := StyleBoxFlat.new()
		box.bg_color = s[1]
		box.content_margin_left = 2.5 * MenuFeel.ART
		box.content_margin_right = 2.5 * MenuFeel.ART
		bar.add_theme_stylebox_override(s[0], box)
