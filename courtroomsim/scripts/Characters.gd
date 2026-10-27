class_name Characters
## Registry of character presets. Cosmetic only.
## A player's appearance travels over the network as {"preset": <id>}; more
## fields (outfits) can be added to that dictionary later.

# id = index. Keep the count in sync with MAX_PRESETS in server/lobby_handlers.py.
const PRESETS := [
	{"name": "Character 1", "path": "res://assets/characters/preset_0.png"},
	{"name": "Character 2", "path": "res://assets/characters/preset_1.png"},
	{"name": "Character 3", "path": "res://assets/characters/preset_2.png"},
	{"name": "Character 4", "path": "res://assets/characters/preset_3.png"},
]

static func count() -> int:
	return PRESETS.size()

static func clamp_id(id) -> int:
	var i := int(id) if (id is int or id is float) else 0
	return i if i >= 0 and i < PRESETS.size() else 0

static func preset_name(id) -> String:
	return PRESETS[clamp_id(id)]["name"]

static var _cache := {}   # path -> trimmed texture

## The preset's texture, cropped to the drawn pixels. Artists can draw on any
## canvas size; the transparent margin is ignored so the character fills its slot.
static func texture_for(id) -> Texture2D:
	var path: String = PRESETS[clamp_id(id)]["path"]
	if _cache.has(path):
		return _cache[path]
	if not ResourceLoader.exists(path):
		return null
	var tex: Texture2D = load(path)
	var out: Texture2D = tex
	var img := tex.get_image()
	if img:
		var used := img.get_used_rect()
		if used.size.x > 0 and used.size != img.get_size():
			var atlas := AtlasTexture.new()
			atlas.atlas = tex
			atlas.region = Rect2(used)
			out = atlas
	_cache[path] = out
	return out

## Texture for an appearance dict as sent by the server ({"preset": n}).
static func texture_for_appearance(appearance) -> Texture2D:
	if appearance is Dictionary:
		return texture_for(appearance.get("preset", 0))
	return texture_for(0)
