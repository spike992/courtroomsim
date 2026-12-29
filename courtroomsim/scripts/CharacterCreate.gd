extends DeskScreen
## Character screen: a police line-up of the presets (cosmetic). The one circled
## in red is enlarged next to it. Opened from the main menu or the lobby;
## returns to whichever opened it.

const PHOTO_AT := Vector2(8, 6)
const FIRST_FEET := Vector2(32, 108)      # where No. 1 stands on the photo, art px
const RING_AT := Vector2(6, 5)
const MUG_AT := Vector2(240, 4)
const MUG_WALL := Vector2(6, 6)           # the picture inside the mugshot...
const MUG_PX := 3.0                       # ...with pixels this big...
const MUG_SIZE := Vector2i(41, 39)        # ...and this many of them
const HEADROOM := 3
const FOOT := 9                           # one foot on the height chart, big pixels
const SLATE := Rect2(10, 129, 114, 28)
const CHALK := Color8(232, 228, 216)

var photo: PaperSheet
var mug: PaperSheet
var note: PaperSheet
var save_btn: TagButton
var _suspects: Array[Suspect] = []
var _ring: ArtSprite
var _figure: Sprite2D
var _name: Label
var _number: Label
var _ring_tween: Tween
var _selected := 0
var _saved := false

func _ready() -> void:
	super()
	note = PaperSheet.new("lineup_note", Vector2(16, 146))
	photo = PaperSheet.new("lineup", PHOTO_AT)
	mug = PaperSheet.new("mugshot", MUG_AT, 3)
	for p in [note, photo, mug]:
		stage.add_child(p)
	note.write("Which one is you?", Vector2(10, 7), 60)
	for i in Characters.count():
		var feet := FIRST_FEET + Vector2(i * Suspect.SPACE.x, 0)
		var s := Suspect.new(i, feet)
		photo.add_child(s)
		s.pressed.connect(_select.bind(i))
		_suspects.append(s)
		var number := photo.write("No. %d" % (i + 1), Vector2(feet.x - Suspect.SPACE.x / 2.0, 126))
		number.size.x = Suspect.SPACE.x * MenuFeel.ART
		number.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_ring = ArtSprite.new("marker_ring", 4)
	photo.add_child(_ring)

	_figure = Sprite2D.new()
	_figure.centered = false
	_figure.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_figure.scale = Vector2.ONE * MenuFeel.ART * MUG_PX
	_figure.region_enabled = true
	mug.add_child(_figure)
	_number = mug.write("", SLATE.position + Vector2(0, 3), 30, CHALK)
	_name = mug.write("", SLATE.position + Vector2(0, 14), 30, CHALK)
	for l: Label in [_number, _name]:
		l.size.x = SLATE.size.x * MenuFeel.ART
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var soon := mug.write("Outfits: coming soon", Vector2(0, 163))
	soon.size.x = mug.size.x
	soon.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER

	save_btn = TagButton.new("Save", MUG_AT + Vector2(29, 185))
	stage.add_child(save_btn)
	save_btn.pressed.connect(_on_save)

	_link()
	_circle(Characters.clamp_id(GameState.character), false)
	put(photo, Vector2(-240, 0))
	put(note, Vector2(-240, 0))
	put(mug, Vector2(160, 0))
	put(save_btn, Vector2(0, 40))
	arrive()

func _select(i: int) -> void:
	if _saved or leaving or i == _selected:
		return
	_circle(i, true)
	Desk.play("pen")
	mug.slide(Vector2(0, -12), Vector2.ZERO, MenuFeel.SHEET_SWAP)

func _circle(i: int, drawn: bool) -> void:
	_selected = i
	for s in _suspects.size():
		_suspects[s].chosen = s == i
	_ring.at = RING_AT + Vector2(i * Suspect.SPACE.x, 0)
	if _ring_tween:
		_ring_tween.kill()
	_ring.frame = 0 if drawn else 3
	if drawn:                                   # the pencil goes round
		_ring_tween = create_tween()
		for f in 3:
			_ring_tween.tween_interval(MenuFeel.RING_FRAME)
			_ring_tween.tween_callback(func(): _ring.frame = f + 1)

	_name.text = Characters.preset_name(i)
	_number.text = "Suspect No. %d" % (i + 1)

	# The camera comes down by whole feet for short suspects, so every face is at
	# the same height; whoever is taller than the picture is cut off at the edge.
	var tex := Characters.texture_for(i)
	_figure.texture = tex
	if tex == null:
		return
	var size_px := Vector2i(tex.get_size())
	var low := clampi((50 - size_px.y - HEADROOM) / FOOT, 0, 2)
	var top := maxi(50 - low * FOOT - size_px.y, 0)
	mug.show_frame(low)
	_figure.region_rect = Rect2(0, 0, size_px.x, mini(size_px.y, MUG_SIZE.y - top))
	_figure.position = (MUG_WALL + Vector2((MUG_SIZE.x - size_px.x) / 2, top) * MUG_PX) * MenuFeel.ART

func _on_save() -> void:
	if _saved or leaving:
		return
	_saved = true
	GameState.character = _selected
	GameState.save_profile()
	# already in a room? tell the others so the seat cards update
	if GameState.room_code != "":
		NetworkManager.send("SET_APPEARANCE", {"appearance": GameState.appearance()})
	mug.stamp("ink_booked", Vector2(77, 13))         # on the pale wall, next to the head
	var tw := create_tween()
	tw.tween_interval(MenuFeel.IMPACT_AT + MenuFeel.ADMIT_HOLD)
	tw.tween_callback(leave_to.bind(GameState.character_return))

func go_back() -> void:
	leave_to(GameState.character_return)

func set_items_active(on: bool) -> void:
	super(on)
	for s in _suspects:
		s.active = on
	save_btn.enable(on)

func first_item() -> Control:
	return _suspects[_selected]

func _link() -> void:
	var n := _suspects.size()
	for i in n:
		var s := _suspects[i]
		s.focus_neighbor_left = s.get_path_to(_suspects[(i - 1 + n) % n])
		s.focus_neighbor_right = s.get_path_to(_suspects[i + 1] if i + 1 < n else save_btn as Control)
		s.focus_neighbor_bottom = s.get_path_to(back if i < n / 2 else save_btn as Control)
		s.focus_neighbor_top = NodePath(".")
	for b: Control in [back, save_btn]:
		b.focus_neighbor_top = b.get_path_to(_suspects[0 if b == back else n - 1])
		b.focus_neighbor_bottom = NodePath(".")
	back.focus_neighbor_right = back.get_path_to(save_btn)
	save_btn.focus_neighbor_left = save_btn.get_path_to(back)
	var all: Array = _suspects + [save_btn, back]
	for i in all.size():
		all[i].focus_next = all[i].get_path_to(all[(i + 1) % all.size()])
		all[i].focus_previous = all[i].get_path_to(all[i - 1])
