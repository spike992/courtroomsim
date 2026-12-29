class_name Seat
extends DeskItem
## One of the three seats in the lobby: a banner in the colour of the role, a
## chair on a platform, and whoever took it standing in front. A free seat is
## dark and can be clicked; a brass nameplate goes on when somebody sits down
## and the lamp above lights up when they're ready.

const ROLES := {
	"JUDGE":      {"art": "seat_judge", "name": "JUDGE"},
	"PROSECUTOR": {"art": "seat_prosecutor", "name": "PROSECUTOR"},
	"DEFENDANT":  {"art": "seat_defendant", "name": "DEFENDANT"},
}
const WIDE := 100.0
const FLOOR := 80.0                       # the row the feet stand on
const LAMP_AT := Vector2(24, 15)
const PLATE_AT := Vector2(8, 82)
const TAKE_AT := Vector2(22, 85)
const HOST_AT := Vector2(9, 65)
const YOU_AT := Vector2(63, 65)
const CREAM := Color8(247, 236, 200)
const FADED := Color8(150, 132, 112)
enum { EMPTY, TAKEN, READY }              # frames of the picture

var role := ""
var who := {}                             # the player's entry in the player list, {} = free

var _title: Label
var _lamp: ArtSprite
var _figure: Sprite2D
var _stage: Control                       # cuts the figure off at the edge of the platform
var _plate: ArtSprite
var _lines: Array[Label] = []
var _take: ArtSprite
var _take_label: Label
var _host: ArtSprite
var _you: ArtSprite
var _feet := Vector2.ZERO                 # where the figure stands, art px
var _body_tw: Tween
var _plate_tw: Tween
var _lamp_tw: Tween

func _init(seat_role := "JUDGE", spot := Vector2.ZERO) -> void:
	super()
	role = seat_role
	art = ROLES[role].art
	frames = 3
	at = spot
	slide = Vector2(0, -3)

func _ready() -> void:
	super()
	_title = write(ROLES[role].name, Vector2(0, 5), 30, CREAM)
	_title.size.x = WIDE * MenuFeel.ART
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER

	_stage = Control.new()
	_stage.clip_contents = true
	_stage.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stage.size = Vector2(WIDE, FLOOR) * MenuFeel.ART
	skin.add_child(_stage)
	_figure = Sprite2D.new()
	_figure.centered = false
	_figure.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_figure.scale = Vector2.ONE * MenuFeel.ART
	_stage.add_child(_figure)

	_lamp = _part("seat_lamp", 2, LAMP_AT)
	_host = _tag("Host", HOST_AT)
	_you = _tag("You", YOU_AT)
	_plate = _part("seat_plate", 1, PLATE_AT)
	for i in 2:
		_lines.append(_word("", _plate, 84.0))
	_take = _part("small_tag", 3, TAKE_AT)
	_take_label = _word("Take seat", _take, 55.0)
	_take_label.position.y = 4
	_show()

func _part(art_name: String, count: int, spot: Vector2) -> ArtSprite:
	var s := ArtSprite.new(art_name, count)
	s.at = spot
	skin.add_child(s)
	return s

func _tag(text: String, spot: Vector2) -> ArtSprite:
	var s := _part("seat_tag", 1, spot)
	var l := _word(text, s, 30.0)
	l.position.y = 2
	return s

# text on a sprite that is drawn 3x already: positions are art px, letters stay the same size
func _word(text: String, on: ArtSprite, width: float) -> Label:
	var l := Label.new()
	l.text = text
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.scale = Vector2.ONE / MenuFeel.ART
	l.size.x = width * MenuFeel.ART
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", 30)
	l.add_theme_color_override("font_color", CaseFile.INK)
	on.add_child(l)
	return l

func is_free() -> bool:
	return who.is_empty()

func is_lit() -> bool:
	return not is_free() and bool(who.get("ready", false))

## Shows who sits here now ({} = nobody). `animated` = it happened just now.
func seat_player(player: Dictionary, is_host: bool, is_me: bool, animated: bool) -> void:
	var before := who
	who = player
	var same := str(before.get("id", "")) == str(player.get("id", ""))
	if not player.is_empty():
		var names := IdCard.wrap_name(str(player.get("username", "?")), 74.0)
		_lines[0].text = names[0]
		_lines[1].text = names[1]
		_lines[0].position.y = 7.0 if names[1] == "" else 2.0
		_lines[1].position.y = 11.0
	_host.visible = is_host and not is_free()
	_you.visible = is_me and not is_free()
	if same and before.get("appearance", {}) == player.get("appearance", {}) and before.get("ready", false) == player.get("ready", false):
		return
	if not animated:
		_show()
	elif not same:
		if player.is_empty():
			_stand_up()
		else:
			_sit_down()
	else:
		if before.get("appearance", {}) != player.get("appearance", {}):
			_dress()
			_hop()
		if before.get("ready", false) != player.get("ready", false):
			_switch_lamp()

# everything in its place, without any movement
func _show() -> void:
	for tw: Tween in [_body_tw, _plate_tw, _lamp_tw]:
		if tw:
			tw.kill()
	_dress()
	_stand_at(0.0)
	_figure.visible = not is_free()
	_plate.visible = not is_free()
	_plate.at = PLATE_AT
	_lamp.frame = int(is_lit())
	body.frame = READY if is_lit() else EMPTY if is_free() else TAKEN
	_title.add_theme_color_override("font_color", FADED if is_free() else CREAM)
	_take.visible = is_free()

func _dress() -> void:
	if is_free():
		return
	_figure.texture = Characters.texture_for_appearance(who.get("appearance", {}))
	var tall := _figure.texture.get_size() if _figure.texture else Vector2.ZERO
	_feet = Vector2(roundf((WIDE - tall.x) / 2.0), FLOOR - 1 - tall.y)
	_stand_at(0.0)

## `up` = art px above the platform; below it, the figure disappears behind the edge.
func _stand_at(up: float) -> void:
	_figure.position = (_feet - Vector2(0, up)).round() * MenuFeel.ART

func _new_body_tween() -> Tween:
	if _body_tw:
		_body_tw.kill()
	_body_tw = create_tween()
	return _body_tw

func _hop() -> void:
	var tw := _new_body_tween()
	tw.tween_method(_stand_at, 0.0, 3.0, 0.06).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_method(_stand_at, 3.0, 0.0, 0.07).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)

func _sit_down() -> void:
	_show()
	_plate.visible = false
	_lamp.frame = 0
	body.frame = EMPTY
	var tw := _new_body_tween()
	tw.tween_method(_stand_at, MenuFeel.SIT_DROP, 0.0, MenuFeel.SIT_TIME).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		body.frame = TAKEN
		Desk.play("sit")
		DustPuff.spawn(skin, Vector2(WIDE / 2.0, FLOOR), 0))
	tw.tween_method(_stand_at, 2.0, 0.0, 0.08)
	if _plate_tw:
		_plate_tw.kill()
	_plate_tw = create_tween()
	_plate_tw.tween_interval(MenuFeel.SIT_TIME + MenuFeel.PLATE_AFTER)
	_plate_tw.tween_callback(func(): _plate.visible = true)
	_plate_tw.tween_property(_plate, "at", PLATE_AT, 0.07).from(PLATE_AT + Vector2(0, -9)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_plate_tw.tween_callback(func():
		Desk.play("plate")
		if is_lit():
			_switch_lamp())

func _stand_up() -> void:
	_lamp.frame = 0
	body.frame = EMPTY
	_title.add_theme_color_override("font_color", FADED)
	if _lamp_tw:
		_lamp_tw.kill()
	Desk.play("steps")
	var tw := _new_body_tween()
	tw.tween_method(_stand_at, 0.0, 5.0, MenuFeel.STAND_UP_TIME * 0.35).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_method(_stand_at, 5.0, -50.0, MenuFeel.STAND_UP_TIME * 0.65).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func(): _figure.visible = false)
	if _plate_tw:
		_plate_tw.kill()
	_plate_tw = create_tween()
	_plate_tw.tween_property(_plate, "at", PLATE_AT + Vector2(0, 90), MenuFeel.PLATE_FALL).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_plate_tw.tween_callback(func():
		_plate.visible = false
		_take.visible = true
		Desk.play("plate", 0.8))

func _switch_lamp() -> void:
	if _lamp_tw:
		_lamp_tw.kill()
	if not is_lit():
		_lamp.frame = 0
		body.frame = EMPTY if is_free() else TAKEN
		Desk.play("notch", 0.7)
		return
	Desk.play("lamp")
	_hop()
	_light(true)
	_lamp_tw = create_tween()
	var on := true
	for pause: float in MenuFeel.LAMP_FLICKER:
		on = not on
		_lamp_tw.tween_interval(pause)
		_lamp_tw.tween_callback(_light.bind(on))
	_lamp_tw.tween_callback(_light.bind(true))

func _light(on: bool) -> void:
	_lamp.frame = int(on)
	body.frame = READY if on else TAKEN

func _pose() -> void:
	super()
	if _take:
		_take.frame = 2 if _sink > 0.5 else 1 if active and is_out() else 0
		_take_label.modulate.a = 1.0 if active else 0.42
		_take_label.position.y = 6.0 if _take.frame == 2 else 4.0
