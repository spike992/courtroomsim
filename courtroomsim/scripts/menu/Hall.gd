class_name Hall
extends Node2D
## The door to the hallway in the lobby. Players without a seat wait in it, with
## their names on the board above. It opens when somebody comes and closes behind
## the last one.

const DOOR_AT := Vector2(0, 38)
const OPENING := Rect2(9, 48, 44, 64)     # where people stand, art px
const FEET := 62.0                        # from the top of the opening
# the middle of each of 1, 2 or 3 people; the last one stands in front
const PLACES := [[22.0], [14.0, 30.0], [12.0, 32.0, 22.0]]
const NAME_WIDTH := 53.0
const CHALK := Color8(232, 228, 216)
const CHALK_DIM := Color8(136, 136, 152)

var waiting: Array[String] = []           # player ids, in the order they came

var _door: ArtSprite
var _inside: Control
var _names: Array[Label] = []
var _figures := {}                        # player id -> Sprite2D
var _at := {}                             # player id -> x of the middle, art px
var _door_tw: Tween

func _ready() -> void:
	_door = ArtSprite.new("hall_door", 3)
	_door.at = DOOR_AT
	var shade := _door.as_shadow()
	shade.at = DOOR_AT + Vector2(3, 0)
	add_child(shade)
	add_child(_door)
	_inside = Control.new()
	_inside.clip_contents = true
	_inside.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_inside.position = OPENING.position * MenuFeel.ART
	_inside.size = OPENING.size * MenuFeel.ART
	add_child(_inside)
	add_child(ArtSprite.new("hall_board"))
	for i in 3:
		var l := Label.new()
		l.position = Vector2(5, 3 + i * 11) * MenuFeel.ART
		l.size.x = NAME_WIDTH * MenuFeel.ART
		l.clip_text = true
		l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.add_theme_font_size_override("font_size", 30)
		add_child(l)
		_names.append(l)

## `people` = entries of the player list without a seat.
func show_waiting(people: Array, my_id: String, animated: bool) -> void:
	var ids: Array[String] = []
	for p in people:
		ids.append(str(p.get("id", "")))
	_write_names(people, my_id)
	var gone := waiting.filter(func(i): return not i in ids)
	var came := ids.filter(func(i): return not i in waiting)
	waiting = ids
	for id: String in gone:
		_walk_out(id, animated)
	# tall people stand at the back, so nobody disappears behind them
	var line := people.duplicate()
	line.sort_custom(func(a, b): return _height(a) > _height(b))
	for i in line.size():
		_walk_in(line[i], PLACES[mini(line.size(), 3) - 1][mini(i, 2)], i, animated)
	if not came.is_empty() and animated:
		Desk.play("steps" if _door.frame == 2 else "door_open")
	_swing(2 if not ids.is_empty() else 0, animated, not gone.is_empty())

## Somebody went straight from their seat out of the room: the door moves once.
func let_out() -> void:
	if waiting.is_empty():
		_swing_through([1, 2, 1, 0])
	Desk.play("door_close")

func _height(player: Dictionary) -> int:
	var tex := Characters.texture_for_appearance(player.get("appearance", {}))
	return tex.get_height() if tex else 0

func _write_names(people: Array, my_id: String) -> void:
	for i in 3:
		_names[i].add_theme_color_override("font_color", CHALK)
		if i >= people.size():
			_names[i].text = ""
		else:
			_names[i].text = "You" if str(people[i].get("id", "")) == my_id else str(people[i].get("username", "?"))
	if people.is_empty():
		_names[0].text = "The hall"
		_names[1].text = "is empty."
		for i in 2:
			_names[i].add_theme_color_override("font_color", CHALK_DIM)

func _walk_in(player: Dictionary, x: float, order: int, animated: bool) -> void:
	var id := str(player.get("id", ""))
	var tex := Characters.texture_for_appearance(player.get("appearance", {}))
	var new := not _figures.has(id)
	if new:
		var s := Sprite2D.new()
		s.centered = false
		s.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		s.scale = Vector2.ONE * MenuFeel.ART
		_inside.add_child(s)
		_figures[id] = s
		_at[id] = -14.0
	var figure: Sprite2D = _figures[id]
	figure.texture = tex
	figure.z_index = 0
	_inside.move_child(figure, mini(order, _inside.get_child_count() - 1))
	_walk(id, x, animated, MenuFeel.DOOR_FRAME * 2.0 if new and _door.frame != 2 else 0.0)

func _walk_out(id: String, animated: bool) -> void:
	var figure: Sprite2D = _figures.get(id)
	if figure == null:
		return
	if animated:
		var tw := _walk(id, -14.0, true, 0.0)
		tw.tween_callback(figure.queue_free)
	else:
		figure.queue_free()
	_figures.erase(id)

# whole pixels, and a step down and up again on the way
func _walk(id: String, to: float, animated: bool, wait: float) -> Tween:
	var figure: Sprite2D = _figures[id]
	var tall := figure.texture.get_size() if figure.texture else Vector2.ZERO
	var place := func(x: float):
		_at[id] = x
		var bob := absf(sin((x - to) * 0.45)) * 1.6 if absf(x - to) > 0.5 else 0.0
		figure.position = Vector2(x - tall.x / 2.0, FEET - tall.y - bob).round() * MenuFeel.ART
	if figure.has_meta("tw") and figure.get_meta("tw").is_valid():
		figure.get_meta("tw").kill()
	var from: float = _at[id]
	place.call(from if animated else to)
	var tw := figure.create_tween()
	figure.set_meta("tw", tw)
	if animated and not is_equal_approx(from, to):
		tw.tween_interval(maxf(wait, 0.001))
		tw.tween_method(place, from, to, MenuFeel.WALK_TIME * clampf(absf(to - from) / 36.0, 0.35, 1.0))
	else:
		tw.tween_interval(0.001)
	return tw

func _swing(to: int, animated: bool, after_leaving: bool) -> void:
	if not animated:
		if _door_tw:
			_door_tw.kill()
		_door.frame = to
		return
	if to == _door.frame and not (_door_tw and _door_tw.is_valid()):
		return
	_swing_through([1, 2] if to == 2 else [1, 0], MenuFeel.WALK_TIME if to == 0 and after_leaving else 0.0)
	if to == 0:
		_door_tw.tween_callback(Desk.play.bind("door_close"))

func _swing_through(steps: Array, wait := 0.0) -> void:
	if _door_tw:
		_door_tw.kill()
	_door_tw = create_tween()
	if wait > 0.0:
		_door_tw.tween_interval(wait)
	for f: int in steps:
		_door_tw.tween_callback(func(): _door.frame = f)
		_door_tw.tween_interval(MenuFeel.DOOR_FRAME)
