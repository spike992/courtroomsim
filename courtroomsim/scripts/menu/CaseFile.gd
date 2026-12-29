class_name CaseFile
extends DeskItem
## A case file used as a menu button. Call slam() to have the rubber stamp come
## down on it: everything about the impact happens on one frame, then `hit` fires.

signal hit

@export var title := ""
@export var title_size := 60                  # 30, 60 or 90 keep the art-pixel grid
@export var title_at := Vector2(20, 34)
@export var note := ""                        # small line, size 30
@export var note_at := Vector2(15, 41)
@export var ink := ""                         # the mark the stamp leaves
@export var ink_at := Vector2(84, 32)
@export var crossed := false                  # the cursor crosses its fingers here

const INK := Color8(42, 26, 22)

var _ink: ArtSprite
var _note: Label

func _ready() -> void:
	super()
	write(title, title_at, title_size, INK)
	_note = write(note, note_at, 30, INK)
	if crossed:
		set_meta("crossed_fingers", true)
	if ink != "":
		# drawn over the text, but cut off by the shape of the paper: ink can't
		# land next to the file
		var paper := ArtSprite.new(art, frames)
		paper.clip_children = CanvasItem.CLIP_CHILDREN_ONLY
		skin.add_child(paper)
		_ink = ArtSprite.new(ink)
		_ink.scale = Vector2.ONE
		_ink.position = ink_at
		_ink.visible = false
		paper.add_child(_ink)

func set_note(text: String) -> void:
	note = text
	_note.text = text

## Idle: the paper corner lifts and falls back (needs a file with 4 frames).
func curl() -> void:
	if frames < 4 or is_out():
		return
	var tw := create_tween()
	for f in [1, 2, 3, 3, 2, 3, 2, 1, 0]:
		tw.tween_callback(func(): body.frame = f)
		tw.tween_interval(0.09)

func slam() -> void:
	var mark := _ink.frame_size() if _ink else Vector2(70, 28)
	Stamp.slam(self, skin.position / MenuFeel.ART + ink_at + mark / 2.0, func():
		if _ink:
			_ink.visible = true
		knock(MenuFeel.HIT_KNOCK)
		hit.emit())
