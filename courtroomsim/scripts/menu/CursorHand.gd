class_name CursorHand
extends Node
## The gloved hand cursor, everywhere in the game. Points at anything
## clickable, presses on mouse down, and crosses its fingers over a control
## that has the meta "crossed_fingers". Text fields get a text cursor.
## The system draws the cursor, so it's rebuilt when the window changes size.

# file, and the spot that clicks (art pixels from the top left)
const LOOKS := {
	"normal":  {"art": "cursor_normal",  "tip": Vector2(2.5, 1.5)},
	"point":   {"art": "cursor_point",   "tip": Vector2(6, 1.5)},
	"press":   {"art": "cursor_press",   "tip": Vector2(6, 3.5)},
	"crossed": {"art": "cursor_crossed", "tip": Vector2(10.5, 1.5)},
	"text":    {"art": "cursor_text",    "tip": Vector2(4.5, 8.5)},
}
const MAX_PX := 256   # the largest cursor Windows accepts

var look := "normal"
var _images := {}     # look -> {tex, tip} at the current window size
var _px := 0          # screen pixels per art pixel

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_window().size_changed.connect(_rebuild)
	_rebuild()

# hand the cursors back, or they count as leaked when the game closes
func _exit_tree() -> void:
	for shape in [Input.CURSOR_ARROW, Input.CURSOR_POINTING_HAND, Input.CURSOR_IBEAM]:
		Input.set_custom_mouse_cursor(null, shape)

func _rebuild() -> void:
	var unit := get_window().get_final_transform().get_scale().x
	var px := clampi(roundi(unit * MenuFeel.ART * MenuFeel.CURSOR_SIZE), 2, 14)
	if px == _px:
		return
	_px = px
	for n in LOOKS:
		var tex := MenuFeel.art(LOOKS[n].art)
		if tex == null:
			continue
		var img := tex.get_image()
		if img.is_compressed():
			img.decompress()
		var s := mini(px, floori(float(MAX_PX) / maxi(img.get_width(), img.get_height())))
		img.resize(img.get_width() * s, img.get_height() * s, Image.INTERPOLATE_NEAREST)
		_images[n] = {"tex": ImageTexture.create_from_image(img), "tip": (LOOKS[n].tip * s).floor()}
	_set_shape("text", Input.CURSOR_IBEAM)
	_show()

func _set_shape(n: String, shape: Input.CursorShape) -> void:
	if _images.has(n):
		Input.set_custom_mouse_cursor(_images[n].tex, shape, _images[n].tip)

func _show() -> void:
	# every other shape the game can ask for shows the same hand
	for shape in [Input.CURSOR_ARROW, Input.CURSOR_POINTING_HAND]:
		_set_shape(look, shape)

func _process(_delta: float) -> void:
	var now := _pick()
	if now != look:
		look = now
		_show()

func _pick() -> String:
	if Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		return "press"
	var root := get_tree().root
	for w in root.get_embedded_subwindows():   # dialogs and dropdowns sit on top
		if w.visible and Rect2(w.position, w.size).has_point(root.get_mouse_position()):
			if w is PopupMenu:
				return "point"
			return _look_over(w.gui_get_hovered_control())
	return _look_over(root.gui_get_hovered_control())

func _look_over(c: Control) -> String:
	if c == null:
		return "normal"
	if c is BaseButton:
		if c.disabled:
			return "normal"
		return "crossed" if c.has_meta("crossed_fingers") else "point"
	if c is Slider or c is ItemList or c is TabBar:
		return "point"
	return "point" if c.get_cursor_shape(c.get_local_mouse_position()) == Control.CURSOR_POINTING_HAND else "normal"
