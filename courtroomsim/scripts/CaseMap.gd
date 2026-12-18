class_name CaseMap
extends Control
## Top-down map of a case's scene, drawn in ink from the case data's "map"
## section (format: validate_map() in server/cases/__init__.py). Scales to fit
## whatever size it's given. Hover an element to highlight it and see its name,
## note and travel times; places it connects to light up faintly.

const INK := Color(0.17, 0.12, 0.09)
const INK_SOFT := Color(0.17, 0.12, 0.09, 0.5)
const RED_INK := Color(0.68, 0.14, 0.1)
const PAPER := Color8(238, 230, 210)          # matches clipboard_paper.png, so doors can cut walls
const BUILDING_FILL := Color(0.17, 0.12, 0.09, 0.08)
const FURNITURE_FILL := Color(0.17, 0.12, 0.09, 0.05)
const ROAD_FILL := Color(0.17, 0.12, 0.09, 0.13)
const HOVER_FILL := Color(0.16, 0.36, 0.72, 0.28)
const HOVER_LINE := Color(0.16, 0.36, 0.72, 0.9)
const NOTE_BG := Color(0.98, 0.93, 0.62)       # the tooltip is a sticky note
const FONT_SIZE := 20                          # pixel font: keep multiples of 10
const MARKER_HIT_PX := 10.0
const SWING_MAX := 20.0                        # doors wider than this (map units) are drawn as gates
# lower draws first; the walls/fences in "lines" go in at LINES_RANK
const RANK := {"road": 0, "area": 1, "parking": 2, "building": 3, "room": 4, "furniture": 5,
	"window": 7, "door": 8, "marker": 9}
const LINES_RANK := 6
const LABELED := ["road", "parking", "building", "room", "area"]

var _map: Dictionary = {}
var _elements: Array = []    # {data, poly (map units), px (screen units)}, in draw order
var _links: Dictionary = {}  # element id -> {other id -> ["11 min walk", ...]}
var _names: Dictionary = {}  # element id -> name
var _hover := -1
var _scale := 1.0
var _origin := Vector2.ZERO
var _tip: PanelContainer
var _tip_text: RichTextLabel
var _highlight := -1          # element pulsing in red ink (evidence being presented), or -1
var _pulse_t := 0.0

func _ready() -> void:
	set_process(false)
	clip_contents = true
	mouse_exited.connect(func(): _set_hover(-1, Vector2.ZERO))
	resized.connect(_layout)

	_tip = PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = NOTE_BG
	sb.border_color = INK
	sb.set_border_width_all(2)
	sb.set_content_margin_all(8)
	_tip.add_theme_stylebox_override("panel", sb)
	_tip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tip.visible = false
	_tip.z_index = 1
	_tip_text = RichTextLabel.new()
	_tip_text.bbcode_enabled = true
	_tip_text.fit_content = true
	_tip_text.scroll_active = false
	_tip_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_tip_text.custom_minimum_size = Vector2(280, 0)
	_tip_text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tip_text.add_theme_color_override("default_color", INK)
	_tip.add_child(_tip_text)
	add_child(_tip)

func set_map(data: Dictionary) -> void:
	_map = data
	_elements.clear()
	_links.clear()
	_names.clear()
	for e in data.get("elements", []):
		_elements.append({"data": e, "poly": _shape_of(e), "px": PackedVector2Array()})
		_names[str(e.get("id", ""))] = str(e.get("name", ""))
	_elements.sort_custom(func(a, b): return RANK.get(a.data.get("type"), 5) < RANK.get(b.data.get("type"), 5))
	for t in data.get("travel", []):
		var how := "%s %s" % [str(t.get("time", "")), str(t.get("mode", ""))]
		for pair in [[t.get("from"), t.get("to")], [t.get("to"), t.get("from")]]:
			var by_dest: Dictionary = _links.get_or_add(str(pair[0]), {})
			by_dest.get_or_add(str(pair[1]), []).append(how)
	_hover = -1
	_highlight = -1
	_tip.visible = false
	_layout()

func has_map() -> bool:
	return not _map.is_empty()

## Makes one place pulse in red ink, e.g. where a piece of evidence was found.
## An empty or unknown id clears it. Returns whether the place is on this map.
func set_highlight(element_id: String) -> bool:
	_highlight = -1
	for i in _elements.size():
		if element_id != "" and str(_elements[i].data.get("id", "")) == element_id:
			_highlight = i
	_pulse_t = 0.0
	set_process(_highlight >= 0)
	queue_redraw()
	return _highlight >= 0

func place_name(element_id: String) -> String:
	return str(_names.get(element_id, ""))

func _process(delta: float) -> void:
	_pulse_t += delta
	queue_redraw()

# --------------------------------------------------
# geometry
# --------------------------------------------------

func _shape_of(e: Dictionary) -> PackedVector2Array:
	if e.has("rect"):
		var r: Array = e["rect"]
		var x := float(r[0]); var y := float(r[1]); var w := float(r[2]); var h := float(r[3])
		return PackedVector2Array([Vector2(x, y), Vector2(x + w, y), Vector2(x + w, y + h), Vector2(x, y + h)])
	if e.has("shape"):
		var pts := PackedVector2Array()
		for p in e["shape"]:
			pts.append(Vector2(float(p[0]), float(p[1])))
		return pts
	var at: Array = e.get("at", [0, 0])
	return PackedVector2Array([Vector2(float(at[0]), float(at[1]))])   # a marker is a point

func _layout() -> void:
	if _map.is_empty() or size.x <= 0 or size.y <= 0:
		return
	var s: Array = _map.get("size", [100, 100])
	var map_size := Vector2(float(s[0]), float(s[1]))
	_scale = minf(size.x / map_size.x, size.y / map_size.y)
	_origin = ((size - map_size * _scale) / 2.0).floor()
	for el in _elements:
		el.px = _to_px(el.poly)
	queue_redraw()

func _pt(p: Vector2) -> Vector2:
	return _origin + p * _scale

func _to_px(pts: PackedVector2Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	for p in pts:
		out.append(_pt(p))
	return out

func _vec(p: Array) -> Vector2:
	return Vector2(float(p[0]), float(p[1]))

# --------------------------------------------------
# hover
# --------------------------------------------------

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		_set_hover(_hit(event.position), event.position)

func _hit(pos: Vector2) -> int:
	# topmost first, so markers and doors win over the building they sit on
	for i in range(_elements.size() - 1, -1, -1):
		var px: PackedVector2Array = _elements[i].px
		if px.size() == 1:
			if pos.distance_to(px[0]) <= MARKER_HIT_PX:
				return i
		elif Geometry2D.is_point_in_polygon(pos, px):
			return i
	return -1

func _set_hover(i: int, pos: Vector2) -> void:
	if i != _hover:
		_hover = i
		queue_redraw()
		if i >= 0:
			_fill_tip(_elements[i].data)
	_tip.visible = i >= 0
	if i >= 0:
		_place_tip(pos)

func _fill_tip(e: Dictionary) -> void:
	var text := "[b]%s[/b]" % _esc(str(e.get("name", "")))
	if e.get("note", "") != "":
		text += "\n" + _esc(str(e["note"]))
	var by_dest: Dictionary = _links.get(str(e.get("id", "")), {})
	for dest in by_dest:
		text += "\n[color=#2a5ba8]→ %s: %s[/color]" % [_esc(_names.get(dest, dest)), ", ".join(by_dest[dest])]
	_tip_text.text = text
	_tip.reset_size()

func _place_tip(pos: Vector2) -> void:
	var tip_size := _tip.get_combined_minimum_size()
	var at := pos + Vector2(18, 18)
	if at.x + tip_size.x > size.x:
		at.x = pos.x - tip_size.x - 12
	if at.y + tip_size.y > size.y:
		at.y = pos.y - tip_size.y - 12
	_tip.position = at.clamp(Vector2.ZERO, (size - tip_size).max(Vector2.ZERO)).floor()

func _esc(s: String) -> String:
	return s.replace("[", "[lb]")

# --------------------------------------------------
# drawing
# --------------------------------------------------

func _draw() -> void:
	# nothing to draw until the map has been laid out at a real size
	if _map.is_empty() or _elements.is_empty() or _elements[0].px.is_empty():
		return
	var linked: Dictionary = {}
	if _hover >= 0:
		linked = _links.get(str(_elements[_hover].data.get("id", "")), {})

	var lines_drawn := false
	for i in _elements.size():
		var el: Dictionary = _elements[i]
		var type: String = el.data.get("type", "")
		if not lines_drawn and RANK.get(type, 5) > LINES_RANK:
			_draw_lines()
			lines_drawn = true
		_draw_element(type, el.px)
		if linked.has(str(el.data.get("id", ""))) and el.px.size() > 2:
			_outline(el.px, HOVER_LINE, 2.0, true)
	if not lines_drawn:
		_draw_lines()

	for el in _elements:
		if el.data.get("type", "") in LABELED:
			_draw_label(el)
	for ln in _map.get("lines", []):
		if ln.has("text"):
			_draw_centered(str(ln["text"]), _pt(_vec(ln["at"])), INK_SOFT)

	if _highlight >= 0:
		_draw_highlight(_elements[_highlight].px)

	if _hover >= 0:
		var px: PackedVector2Array = _elements[_hover].px
		if px.size() == 1:
			draw_circle(px[0], MARKER_HIT_PX, HOVER_FILL)
			draw_arc(px[0], MARKER_HIT_PX, 0, TAU, 24, HOVER_LINE, 2.0)
		else:
			draw_colored_polygon(px, HOVER_FILL)
			_outline(px, HOVER_LINE, 3.0)

## A red ring (markers) or outline (areas) that breathes in and out.
func _draw_highlight(px: PackedVector2Array) -> void:
	var wave := 0.5 + 0.5 * sin(_pulse_t * TAU / 1.2)
	var line := Color(RED_INK, 0.45 + 0.55 * wave)
	if px.size() == 1:
		var r := MARKER_HIT_PX + 4.0 + 8.0 * wave
		draw_circle(px[0], r, Color(RED_INK, 0.12 * wave))
		draw_arc(px[0], r, 0, TAU, 32, line, 3.0)
	elif px.size() > 2:
		draw_colored_polygon(px, Color(RED_INK, 0.08 + 0.12 * wave))
		_outline(px, line, 3.0 + 2.0 * wave)

func _draw_element(type: String, px: PackedVector2Array) -> void:
	match type:
		"road":
			draw_colored_polygon(px, ROAD_FILL)
		"area":
			_outline(px, INK_SOFT, 1.0, true)
		"parking":
			_outline(px, INK_SOFT, 2.0, true)
		"building":
			draw_colored_polygon(px, BUILDING_FILL)
			_outline(px, INK, 3.0)
		"room":
			_outline(px, INK, 1.0)
		"furniture":
			draw_colored_polygon(px, FURNITURE_FILL)
			_outline(px, INK_SOFT, 1.0)
		"window":
			draw_colored_polygon(px, PAPER)
			_outline(px, INK, 1.0)
			var r := _bounds(px)
			if r.size.x >= r.size.y:
				draw_line(Vector2(r.position.x, r.get_center().y), Vector2(r.end.x, r.get_center().y), INK, 1.0)
			else:
				draw_line(Vector2(r.get_center().x, r.position.y), Vector2(r.get_center().x, r.end.y), INK, 1.0)
		"door":
			_draw_door(px)
		"marker":
			var c := px[0]
			var k := maxf(4.0, 4.0 * _scale)
			draw_line(c + Vector2(-k, -k), c + Vector2(k, k), RED_INK, 3.0)
			draw_line(c + Vector2(-k, k), c + Vector2(k, -k), RED_INK, 3.0)
		_:
			_outline(px, INK, 1.0)

## Doors cut a gap in the wall (paper fill), then draw a swing arc. Wide
## openings (gates) get a dashed line across instead.
func _draw_door(px: PackedVector2Array) -> void:
	var r := _bounds(px)
	draw_rect(r, PAPER)
	var along_x := r.size.x >= r.size.y
	var length := (r.size.x if along_x else r.size.y)
	var a: Vector2
	var b: Vector2
	if along_x:
		a = Vector2(r.position.x, r.get_center().y)
		b = Vector2(r.end.x, r.get_center().y)
	else:
		a = Vector2(r.get_center().x, r.position.y)
		b = Vector2(r.get_center().x, r.end.y)
	var tick := (Vector2(0, 1) if along_x else Vector2(1, 0)) * r.size[1 if along_x else 0] / 2.0
	for p in [a, b]:
		draw_line(p - tick, p + tick, INK, 2.0)
	if length / _scale > SWING_MAX:
		draw_dashed_line(a, b, INK, 2.0, 5.0)
		return
	# leaf swung open 90 degrees from the hinge at `a`, arc back to the far jamb
	if along_x:
		draw_line(a, a + Vector2(0, -length), INK, 1.0)
		draw_arc(a, length, -PI / 2, 0, 12, INK_SOFT, 1.0)
	else:
		draw_line(a, a + Vector2(-length, 0), INK, 1.0)
		draw_arc(a, length, PI / 2, PI, 12, INK_SOFT, 1.0)

func _draw_lines() -> void:
	for ln in _map.get("lines", []):
		if not ln.has("points"):
			continue
		var pts := PackedVector2Array()
		for p in ln["points"]:
			pts.append(_pt(_vec(p)))
		if ln.get("closed", false):
			pts.append(pts[0])
		var style: String = ln.get("style", "wall")
		for i in pts.size() - 1:
			match style:
				"wall":
					draw_line(pts[i], pts[i + 1], INK, 4.0)
				"fence":
					draw_dashed_line(pts[i], pts[i + 1], INK, 2.0, 6.0)
				"dashed":
					draw_dashed_line(pts[i], pts[i + 1], INK_SOFT, 1.0, 4.0)
				_:
					draw_line(pts[i], pts[i + 1], INK_SOFT, 1.0)

func _draw_label(el: Dictionary) -> void:
	var text := str(el.data.get("label", el.data.get("name", "")))
	var r := _bounds(el.px)
	var color := INK if el.data.get("type") in ["building", "room"] else INK_SOFT
	var line_h := FONT_SIZE + 2
	if _text_w(text) <= r.size.x - 6 and r.size.y >= line_h:
		_draw_centered(text, r.get_center(), color)
		return
	# too wide: try two lines, split at the space nearest the middle
	var cut := -1
	for i in text.length():
		if text[i] == " " and (cut < 0 or absi(i - text.length() / 2) < absi(cut - text.length() / 2)):
			cut = i
	if cut < 0 or r.size.y < line_h * 2:
		return   # no room: leave it to the hover tooltip
	var a := text.substr(0, cut)
	var b := text.substr(cut + 1)
	if maxf(_text_w(a), _text_w(b)) > r.size.x - 6:
		return
	_draw_centered(a, r.get_center() - Vector2(0, line_h / 2.0), color)
	_draw_centered(b, r.get_center() + Vector2(0, line_h / 2.0), color)

func _text_w(text: String) -> float:
	return get_theme_default_font().get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, FONT_SIZE).x

func _draw_centered(text: String, center: Vector2, color: Color) -> void:
	var font := get_theme_default_font()
	var sz := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, FONT_SIZE)
	var base := center + Vector2(-sz.x / 2.0, font.get_ascent(FONT_SIZE) - sz.y / 2.0)
	draw_string(font, base.floor(), text, HORIZONTAL_ALIGNMENT_LEFT, -1, FONT_SIZE, color)

func _outline(px: PackedVector2Array, color: Color, width: float, dashed := false) -> void:
	for i in px.size():
		var a := px[i]
		var b := px[(i + 1) % px.size()]
		if dashed:
			draw_dashed_line(a, b, color, width, 6.0)
		else:
			# overshoot by half the width so thick corners close up
			var d := (b - a).normalized() * width / 2.0
			draw_line(a - d, b + d, color, width)

func _bounds(px: PackedVector2Array) -> Rect2:
	var r := Rect2(px[0], Vector2.ZERO)
	for p in px:
		r = r.expand(p)
	return r
