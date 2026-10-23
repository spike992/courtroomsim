extends Control
## Character screen: pick one of the presets (cosmetic). Opened from the main
## menu or the lobby; returns to whichever opened it.

@onready var preview_tex: TextureRect = $Center/VBox/Body/Preview/Frame/Tex
@onready var preview_name: Label      = $Center/VBox/Body/Preview/Name
@onready var grid: GridContainer      = $Center/VBox/Body/Pick/Grid
@onready var save_btn: Button         = $Center/VBox/Row/SaveBtn
@onready var back_btn: Button         = $Center/VBox/Row/BackBtn

var _selected := 0
var _buttons: Array[Button] = []

func _ready() -> void:
	var group := ButtonGroup.new()
	for i in Characters.count():
		var b := Button.new()
		b.toggle_mode = true
		b.button_group = group
		b.icon = Characters.texture_for(i)
		b.expand_icon = true
		b.text = Characters.preset_name(i)
		b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		b.custom_minimum_size = Vector2(120, 150)
		b.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		b.pressed.connect(_select.bind(i))
		grid.add_child(b)
		_buttons.append(b)

	save_btn.pressed.connect(_on_save)
	back_btn.pressed.connect(func(): SceneRouter.goto(GameState.character_return))
	_select(Characters.clamp_id(GameState.character))

func _select(i: int) -> void:
	_selected = i
	_buttons[i].set_pressed_no_signal(true)
	preview_tex.texture = Characters.texture_for(i)
	preview_name.text = Characters.preset_name(i)

func _on_save() -> void:
	GameState.character = _selected
	GameState.save_profile()
	# already in a room? tell the others so the seat cards update
	if GameState.room_code != "":
		NetworkManager.send("SET_APPEARANCE", {"appearance": GameState.appearance()})
	SceneRouter.goto(GameState.character_return)
