extends DeskScreen
## The role reveal: silence in court, a sealed envelope lands on the bench, the
## seal breaks, and the letter inside tells you who you are in this trial.
##
## Runs by itself (all times are REVEAL_* in MenuFeel) and goes on to the
## courtroom. There's no way back from here, so no Back plate and no Esc.

# ink and room light in the colour of the seat, and what the player is here for
const ROLES := {
	"JUDGE":      {"name": "Judge", "seal": 0, "ink": Color8(52, 82, 122), "light": Color(0.68, 0.82, 1.15),
		"goal": ["Your job is to find out", "who lies"]},
	"PROSECUTOR": {"name": "Prosecutor", "seal": 1, "ink": Color8(160, 44, 48), "light": Color(1.12, 0.70, 0.70),
		"goal": ["Make the judge say", "GUILTY"]},
	"DEFENDANT":  {"name": "Defendant", "seal": 2, "ink": Color8(40, 110, 72), "light": Color(0.70, 1.02, 0.80),
		"goal": ["Make the judge say", "NOT GUILTY"]},
}
const ENVELOPE_AT := Vector2(58, 92)      # where it lands, art px on the stage
const DROP := 250.0                       # how high it falls from
const SINK := 58.0                        # it moves down while the letter comes out
const HINGE := 62.0                       # row of the flap picture that sits on the envelope's top edge
const SEAL_AT := Vector2(110, 40)         # on the envelope
const LETTER_AT := Vector2(66, 4)         # where the letter ends up
const LETTER_IN := 94.0                   # how much lower it is inside the envelope
const PHOTO := Rect2(17, 45, 50, 86)      # the picture in the photo, on the letter
const ROLE_SEAL_AT := Vector2(201, 88)
const TEXT_X := 80.0

var _role := {}
var _dust: Node2D                         # behind the envelope
var _shade: ArtSprite
var _back_side: ArtSprite                 # inside of the envelope
var _flap: ArtSprite
var _front: Node2D                        # the pocket with the address, in front of the letter
var _seal: ArtSprite
var _clip: Control                        # the letter never shows below the envelope
var _letter: PaperSheet
var _title: Label
var _goal: Array[Label] = []
var _ribbon: ArtSprite                    # the role's seal on the letter
var _tl: Tween

func _ready() -> void:
	super()
	_role = ROLES.get(GameState.role, ROLES.JUDGE)
	back.visible = false
	_build()
	_fall_to(DROP)
	GameState.role_revealed = true

	_tl = create_tween().set_parallel()
	_at(MenuFeel.REVEAL_GAVEL, _order_in_court)
	_tl.tween_method(_dim, 1.0, MenuFeel.REVEAL_DARK, 0.3).set_delay(MenuFeel.REVEAL_GAVEL)
	_tl.tween_method(_fall_to, DROP, 0.0, MenuFeel.REVEAL_FALL).set_delay(MenuFeel.REVEAL_ENVELOPE) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_at(MenuFeel.REVEAL_ENVELOPE + MenuFeel.REVEAL_FALL, _land)
	_at(MenuFeel.REVEAL_CRACK, _crack)
	_at(MenuFeel.REVEAL_OPEN, _break_seal)
	for f in range(1, 5):
		_at(MenuFeel.REVEAL_OPEN + f * MenuFeel.REVEAL_FLAP_FRAME, _fold.bind(f))
	_at(MenuFeel.REVEAL_RISE, _write_letter)
	_tl.tween_method(_pull_out, 0.0, 1.0, MenuFeel.REVEAL_RISE_TIME).set_delay(MenuFeel.REVEAL_RISE) \
		.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	_at(MenuFeel.REVEAL_ROLE - MenuFeel.IMPACT_AT, func():
		Stamp.slam(_letter, ROLE_SEAL_AT + Vector2(23, 23), _show_role))
	_at(MenuFeel.REVEAL_GOAL, _show_goal)
	_at(MenuFeel.REVEAL_END, _go_on)

func _at(seconds: float, what: Callable) -> void:
	_tl.tween_callback(what).set_delay(seconds)

# --------------------------------------------------
# building it
# --------------------------------------------------

func _build() -> void:
	_dust = Node2D.new()
	_back_side = ArtSprite.new("envelope_back")
	_shade = _back_side.as_shadow()
	_flap = ArtSprite.new("envelope_flap", 5)
	_clip = Control.new()
	_clip.clip_contents = true
	_clip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_letter = PaperSheet.new("letter")
	_letter.visible = false
	_front = Node2D.new()
	_seal = ArtSprite.new("wax_seal", 4)
	for n: Node in [_dust, _shade, _back_side, _clip, _front, _flap, _seal]:
		stage.add_child(n)
	_front.add_child(ArtSprite.new("envelope_front"))
	_clip.add_child(_letter)

	var to := Label.new()
	to.position = Vector2(8, 88) * MenuFeel.ART
	to.size = Vector2(252, 22) * MenuFeel.ART
	to.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	to.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	to.clip_text = true
	to.add_theme_color_override("font_color", CaseFile.INK)
	var who := GameState.username if GameState.username != "" else "Your Honor"
	for how: Array in [["For %s's eyes only", 60], ["For %s's eyes only", 30], ["For %s", 30]]:     # the first one that fits
		to.text = how[0] % who
		to.add_theme_font_size_override("font_size", how[1])
		if to.get_theme_font("font").get_string_size(to.text, HORIZONTAL_ALIGNMENT_LEFT, -1, how[1]).x <= to.size.x - 24:
			break
	_front.add_child(to)

# The case arrives together with the role, but a moment after this screen has been
# asked for, so the letter is written just before it comes out.
func _write_letter() -> void:
	Desk.play("form_open")
	var info: Dictionary = GameState.case_payload
	var accused = info.get("public_summary", {}).get("defendant", {})
	var name_: String = str(accused.name) if accused is Dictionary and accused.has("name") else "the defendant"
	_letter.write("The People vs. %s" % name_, Vector2(62, 9))
	_letter.write(str(info.get("title", "")), Vector2(62, 20), 30, IdCard.PEN)
	_letter.write("You are the", Vector2(TEXT_X, 36), 60)
	_title = _letter.write(_role.name, Vector2(TEXT_X, 54), 90, _role.ink)
	_goal = [_letter.write(_role.goal[0], Vector2(TEXT_X, 95)), _letter.write(_role.goal[1], Vector2(TEXT_X, 106), 60, _role.ink)]
	for l: Label in [_title] + _goal:
		l.visible = false

	# the photo: bigger pixels, like every photo on the desk
	var frame := Control.new()
	frame.clip_contents = true
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.position = PHOTO.position * MenuFeel.ART
	frame.size = PHOTO.size * MenuFeel.ART
	_letter.add_child(frame)
	var me := Sprite2D.new()
	me.texture = Characters.texture_for_appearance(GameState.appearance())
	me.centered = false
	me.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	me.scale = Vector2.ONE * MenuFeel.ART * 2.0
	if me.texture:
		var tall := me.texture.get_size() * 2.0
		me.position = Vector2(roundf((PHOTO.size.x - tall.x) / 4.0) * 2.0, maxf(6.0, PHOTO.size.y - tall.y)) * MenuFeel.ART
	frame.add_child(me)

	_ribbon = ArtSprite.new("role_seal", 3)
	_ribbon.frame = _role.seal
	_ribbon.at = ROLE_SEAL_AT
	_ribbon.visible = false
	_letter.add_child(_ribbon)
	_letter.visible = true

# --------------------------------------------------
# what happens
# --------------------------------------------------

func _order_in_court() -> void:
	Desk.play("gavel")
	Desk.shake(MenuFeel.GAVEL_SHAKE)
	Desk.murmur(0.0, MenuFeel.MURMUR_HUSH)

# the room goes dark, what lies on the bench stays bright
func _dim(k: float) -> void:
	for n: CanvasItem in [courtroom, bench, under_bench]:
		n.modulate = Color(k, k, k)

## Puts the envelope `up` art px above the bench...
func _fall_to(up: float) -> void:
	var margin := stage.position.y / MenuFeel.ART if up > 0.0 else 0.0
	_place(ENVELOPE_AT - Vector2(0, up + margin * up / DROP))
	_shade.at = ENVELOPE_AT + Vector2(3, 4) + Vector2(up * 0.2, 0)
	_shade.modulate.a = MenuFeel.SHADOW_COLOR.a * (1.0 - up / DROP)

## ...and this moves it while the letter comes out.
func _pull_out(k: float) -> void:
	_place(ENVELOPE_AT + Vector2(0, SINK * k))
	_shade.at = _back_side.at + Vector2(3, 4)
	_letter.at = LETTER_AT - _clip.position / MenuFeel.ART + Vector2(0, lerpf(LETTER_IN, 0.0, k))

func _place(spot: Vector2) -> void:
	_back_side.at = spot
	_flap.at = spot - Vector2(0, HINGE)
	_front.position = spot.round() * MenuFeel.ART
	_seal.at = spot + SEAL_AT
	var top := -stage.position.y                       # tall windows show more above the stage
	_clip.position = Vector2(0, top)
	_clip.size = Vector2(stage.size.x, maxf(0.0, (spot.round().y + 108.0) * MenuFeel.ART - top))

func _land() -> void:
	Desk.play("sit")
	Desk.shake(MenuFeel.STAMP_SHAKE)
	DustPuff.spawn(_dust, ENVELOPE_AT + Vector2(24, 112))
	DustPuff.spawn(_dust, ENVELOPE_AT + Vector2(244, 112))

func _crack() -> void:
	_seal.frame = 1
	Desk.play("seal")

# both halves jump off
func _break_seal() -> void:
	_seal.visible = false
	Desk.play("page")
	for side: int in [-1, 1]:
		var half := ArtSprite.new("wax_seal", 4)
		half.frame = 2 if side < 0 else 3
		half.at = _seal.at
		half.z_index = 4
		stage.add_child(half)
		var from := _seal.at
		var tw := half.create_tween()
		tw.tween_method(func(t: float): half.at = from + Vector2(side * 210.0 * t, -170.0 * t + 900.0 * t * t), 0.0, 0.6, 0.6)
		tw.tween_callback(half.queue_free)

func _fold(i: int) -> void:
	_flap.frame = i
	if i == 3:                                         # it's up now: the letter passes in front of it
		stage.move_child(_flap, _back_side.get_index() + 1)

func _show_role() -> void:
	_ribbon.visible = true
	_title.visible = true
	Desk.play("reveal")
	Desk.shake(MenuFeel.REVEAL_SHAKE)
	var light: Color = _role.light
	var flash := create_tween()
	flash.tween_method(func(k: float):
		for n: CanvasItem in [courtroom, bench, under_bench]:
			n.modulate = Color(light.r * k, light.g * k, light.b * k), 1.45, 0.85, 0.5) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)

func _show_goal() -> void:
	Desk.play("pen")
	var tw := create_tween()
	for l in _goal:
		l.visible = true
		l.visible_ratio = 0.0
		tw.tween_property(l, "visible_ratio", 1.0, 0.18)

# The trial has begun by now; the server sends its first phase right behind the
# role. If somebody's line went dead right then, that phase never comes: the
# lobby knows what to say about it and how to go on.
func _go_on() -> void:
	var patience := MenuFeel.REVEAL_PATIENCE
	while GameState.current_phase == "" and patience > 0.0 and NetworkManager.is_open():
		await get_tree().process_frame
		patience -= get_process_delta_time()
	leaving = true
	_go("game" if GameState.current_phase != "" else "lobby", 0.25)

# --------------------------------------------------
# nothing to click or press here
# --------------------------------------------------

func go_back() -> void:
	pass

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
