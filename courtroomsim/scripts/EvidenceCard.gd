class_name EvidenceCard
extends Control
## One evidence card from a case file: the picture and name on the front, the
## description on the back. Click it to flip it over (and back).
##
## Art is pixel art at ART_SIZE, shown at a whole-number scale with nearest
## filtering. Until a card's image exists at its "image" path, a placeholder
## (a colored block with the card's name) stands in, so art can be dropped in
## later without touching code or data.

signal flipped(showing_back: bool)

const ART_SIZE := Vector2i(96, 72)    # every evidence image is drawn at this size
const PAD := 8
const NAME_H := 44                    # two lines of the 20 px pixel font
const INK := Color(0.17, 0.12, 0.09)
const INK_SOFT := Color(0.4, 0.31, 0.23)
const PAPER := Color8(238, 230, 210)
const PAPER_BACK := Color8(226, 214, 186)
const RED_INK := Color(0.68, 0.14, 0.1)
const ROLE_COLOR := {"PROSECUTOR": Color("ef4444"), "DEFENDANT": Color("22c55e")}

var data: Dictionary = {}
var showing_back := false
var presented_by := ""                # role that put it in the court record, or ""
var _px_scale := 3
var _front: Control
var _back: Control
var _stamp: Label
var _flipping := false

## card: {id, name, description, image, map_location, shared}
func setup(card: Dictionary, px_scale := 3) -> void:
	data = card
	_px_scale = px_scale
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var art_size := Vector2(ART_SIZE * px_scale)
	custom_minimum_size = Vector2(art_size.x + PAD * 2, PAD + art_size.y + 6 + NAME_H + PAD)
	size = custom_minimum_size
	pivot_offset = (size / 2.0).floor()
	for c in get_children():
		c.queue_free()

	# front: picture + name
	_front = _panel(PAPER)
	var art := make_art(card, px_scale)
	art.position = Vector2(PAD, PAD)
	_front.add_child(art)
	var name_lbl := _label(str(card.get("name", "")), 20, INK)
	name_lbl.position = Vector2(PAD, PAD + art_size.y + 6)
	name_lbl.size = Vector2(art_size.x, NAME_H)
	name_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	name_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_front.add_child(name_lbl)
	if card.get("shared", false):
		var tag := _label("BOTH SIDES", 10, PAPER)
		tag.autowrap_mode = TextServer.AUTOWRAP_OFF
		tag.position = Vector2(PAD + 4, PAD + 4)
		var bg := StyleBoxFlat.new()
		bg.bg_color = INK
		bg.set_content_margin_all(3)
		tag.add_theme_stylebox_override("normal", bg)
		_front.add_child(tag)

	# back: name + description
	_back = _panel(PAPER_BACK)
	_back.visible = false
	var back_name := _label(str(card.get("name", "")), 20, RED_INK)
	back_name.position = Vector2(PAD, PAD)
	back_name.size = Vector2(art_size.x, 22)
	_back.add_child(back_name)
	var desc_text := str(card.get("description", ""))
	var desc_h := size.y - PAD * 2 - 30
	var desc := _label(desc_text, _desc_font_size(desc_text, art_size.x, desc_h), INK)
	desc.position = Vector2(PAD, PAD + 30)
	desc.size = Vector2(art_size.x, desc_h)
	desc.clip_text = true
	_back.add_child(desc)

	_stamp = _label("", 20, RED_INK)
	_stamp.position = Vector2(PAD, size.y - PAD - NAME_H - 30)
	_stamp.size = Vector2(art_size.x, 26)
	_stamp.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(PAPER, 0.92)
	sb.border_color = RED_INK
	sb.set_border_width_all(2)
	_stamp.add_theme_stylebox_override("normal", sb)
	_stamp.visible = false
	add_child(_stamp)
	showing_back = false

## Marks the card as already in the court record ("" clears it).
func set_presented(by_role: String) -> void:
	presented_by = by_role
	_stamp.visible = by_role != "" and not showing_back
	_stamp.text = "BY THE %s" % ("PROSECUTION" if by_role == "PROSECUTOR" else "DEFENSE")
	modulate = Color(1, 1, 1, 0.8) if by_role != "" else Color.WHITE

func flip() -> void:
	if _flipping or _front == null:
		return
	_flipping = true
	var tw := create_tween().set_trans(Tween.TRANS_SINE)
	tw.tween_property(self, "scale:x", 0.0, 0.1).set_ease(Tween.EASE_IN)
	await tw.finished
	showing_back = not showing_back
	_front.visible = not showing_back
	_back.visible = showing_back
	_stamp.visible = presented_by != "" and not showing_back
	tw = create_tween().set_trans(Tween.TRANS_SINE)
	tw.tween_property(self, "scale:x", 1.0, 0.1).set_ease(Tween.EASE_OUT)
	await tw.finished
	_flipping = false
	flipped.emit(showing_back)

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		flip()
		accept_event()

func _notification(what: int) -> void:
	if what == NOTIFICATION_MOUSE_ENTER and _front:
		self_modulate = Color(1.06, 1.06, 1.06)
	elif what == NOTIFICATION_MOUSE_EXIT:
		self_modulate = Color.WHITE

func _panel(bg: Color) -> Panel:
	var p := Panel.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = INK
	sb.set_border_width_all(2)
	p.add_theme_stylebox_override("panel", sb)
	p.size = size
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(p)
	return p

## The pixel font at 20 if the text fits the box, else at 10. Uses the font's
## measured metrics (about 10.5 px per character, 22 px per line at size 20),
## with a line of slack for word wrapping.
static func _desc_font_size(text: String, width: float, height: float) -> int:
	var per_line := maxi(1, int(width / 10.5))
	var lines := ceili(float(text.length()) / per_line) + 1
	return 20 if lines * 22 <= height else 10

static func _label(text: String, font_size: int, color: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", color)
	return l

# --------------------------------------------------
# art
# --------------------------------------------------

## The card's picture at ART_SIZE * px_scale: the image file if it exists,
## otherwise a colored placeholder with the card's name on it.
static func make_art(card: Dictionary, px_scale: int) -> Control:
	var art_size := Vector2(ART_SIZE * px_scale)
	var path := str(card.get("image", ""))
	if path != "" and ResourceLoader.exists(path):
		var tr := TextureRect.new()
		tr.texture = load(path)
		tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_SCALE
		tr.custom_minimum_size = art_size
		tr.size = art_size
		tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		return tr

	var block := ColorRect.new()
	block.color = placeholder_color(str(card.get("id", "")))
	block.custom_minimum_size = art_size
	block.size = art_size
	block.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var inner := ReferenceRect.new()   # a thin frame so it reads as "picture goes here"
	inner.border_color = Color(1, 1, 1, 0.35)
	inner.border_width = px_scale
	inner.editor_only = false
	inner.position = Vector2(px_scale * 3, px_scale * 3)
	inner.size = art_size - Vector2(px_scale * 6, px_scale * 6)
	inner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	block.add_child(inner)
	var lbl := _label(str(card.get("name", "?")), 10 * maxi(1, px_scale - 1), Color(1, 1, 1))
	lbl.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	lbl.add_theme_constant_override("outline_size", px_scale)
	lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	lbl.position = Vector2(px_scale * 6, px_scale * 6)
	lbl.size = art_size - Vector2(px_scale * 12, px_scale * 12)
	block.add_child(lbl)
	return block

## A muted color per card, the same on every client.
static func placeholder_color(id: String) -> Color:
	var h := float(absi(hash(id)) % 360) / 360.0
	return Color.from_hsv(h, 0.38, 0.5)
