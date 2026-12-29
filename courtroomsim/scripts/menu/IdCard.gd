class_name IdCard
extends DeskItem
## The player's court ID, held by a paperclip. Click it to change the name.

const WINDOW := Rect2(8, 19, 30, 38)      # where the portrait goes on the card
const TEXT_X := 44.0
const LINES := [18.0, 33.0]               # tops of the two lines to write on
const TEXT_WIDTH := 70.0
const FONT_SIZE := 30
const SMALL_TALK := ["Oath: pending", "Alibi: thin", "Record: clean?", "Status: sworn"]
const HINT := "Change name?"
const PEN := Color8(47, 82, 127)

var _portrait: Sprite2D
var _name: Array[Label] = []
static var _talk := ""      # stays the same for the whole run

func _ready() -> void:
	super()
	_portrait = Sprite2D.new()
	_portrait.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_portrait.centered = false
	_portrait.region_enabled = true
	_portrait.scale = Vector2(MenuFeel.ART, MenuFeel.ART)
	skin.add_child(_portrait)
	for y in LINES:
		_name.append(write("", Vector2(TEXT_X, y), FONT_SIZE, CaseFile.INK))
	var clip := Sprite2D.new()
	clip.texture = load("res://assets/ui/paperclip.png")   # drawn 3x already
	clip.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	clip.centered = false
	clip.position = Vector2(8, -6) * MenuFeel.ART
	skin.add_child(clip)
	if _talk == "":
		_talk = SMALL_TALK.pick_random()
	focus_entered.connect(refresh)
	focus_exited.connect(refresh)
	refresh()

## Shows the current name and portrait from GameState.
func refresh() -> void:
	var lines := wrap_name(GameState.username, TEXT_WIDTH)
	_name[0].text = lines[0]
	_name[1].text = lines[1]
	_name[1].add_theme_color_override("font_color", CaseFile.INK)
	if lines[1] == "":          # a short name leaves the second line free
		_name[1].text = HINT if has_focus() else _talk
		_name[1].add_theme_color_override("font_color", PEN)

	var tex := Characters.texture_for(GameState.character)
	_portrait.texture = tex
	if tex == null:
		return
	# the figure without its empty border, standing on the bottom of the photo
	var used := Rect2(tex.get_image().get_used_rect())
	used.size = used.size.min(WINDOW.size)
	_portrait.region_rect = used
	_portrait.position = (WINDOW.position + Vector2((WINDOW.size.x - used.size.x) / 2.0, WINDOW.size.y - used.size.y)).floor() * MenuFeel.ART

## A name on one line of `width` art px if it fits, else on two: broken at a
## space where possible.
static func wrap_name(text: String, width: float) -> Array[String]:
	var font := ThemeDB.get_project_theme().default_font
	var fits := func(t: String) -> bool:
		return font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, FONT_SIZE).x <= width * MenuFeel.ART
	if fits.call(text):
		return [text, ""]
	var cut := text.length()
	while cut > 1 and not fits.call(text.left(cut)):
		cut -= 1
	var space := text.left(cut + 1).rfind(" ")
	if space > 0:
		cut = space
	var rest := text.substr(cut).strip_edges()
	if not fits.call(rest):
		while rest.length() > 1 and not fits.call(rest + "."):
			rest = rest.left(-1)
		rest += "."
	return [text.left(cut), rest]
