class_name DocketRow
extends DeskItem
## One public room on the docket: name, host, how many are in, and a lock.

const COUNT_X := 146.0
const LOCK_AT := Vector2(133, 7)

var room_id := ""
var _lines: Array[Label] = []
var locked := false
var chosen := false:
	set(v):
		chosen = v
		stay_out = v

func _init(room: Dictionary, row: int, pitch: float) -> void:
	super()
	room_id = str(room.get("room_id", ""))
	locked = bool(room.get("has_password", false))
	art = "docket_row"
	frames = 3
	flat = true
	slide = Vector2.ZERO
	at = Vector2(0, row * pitch)
	set_meta("room", room)

func _ready() -> void:
	super()
	var room: Dictionary = get_meta("room")
	var count := int(room.get("count", 0))
	_lines = [_line(str(room.get("name", "?")), 2, CaseFile.INK), _line("Host: " + str(room.get("host", "?")), 13, IdCard.PEN)]
	make_room(0.0)
	write("%d/3" % count, Vector2(COUNT_X, 7), 30, PaperSheet.RED if count >= 3 else CaseFile.INK)
	if locked:
		var lock := ArtSprite.new("lock")
		lock.at = LOCK_AT
		skin.add_child(lock)

# long names end in dots before they reach the lock
func _line(text: String, y: float, color: Color) -> Label:
	var l := write(text, Vector2(6, y), 30, color)
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	return l

## Shortens both lines, so a stamp of that width (art px) fits next to them.
func make_room(ink: float) -> void:
	for l in _lines:
		l.size.x = (LOCK_AT.x - 9 - ink) * MenuFeel.ART

func _pose() -> void:
	super()
	body.frame = 2 if chosen else (1 if is_out() else 0)
