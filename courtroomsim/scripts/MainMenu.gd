extends Control
## Main menu. Entry point after boot/connect.

@onready var name_label: Label     = $Center/VBox/NameRow/NameLabel
@onready var change_btn: Button    = $Center/VBox/NameRow/ChangeBtn
@onready var portrait: TextureRect = $Center/VBox/NameRow/Portrait
@onready var play_btn: Button      = $Center/VBox/PlayBtn
@onready var character_btn: Button = $Center/VBox/CharacterBtn
@onready var howto_btn: Button     = $Center/VBox/HowToBtn
@onready var settings_btn: Button  = $Center/VBox/SettingsBtn
@onready var quit_btn: Button      = $Center/VBox/QuitBtn

func _ready() -> void:
	_refresh_name()
	play_btn.pressed.connect(func(): SceneRouter.goto("play"))
	character_btn.pressed.connect(func():
		GameState.character_return = "menu"
		SceneRouter.goto("character")
	)
	howto_btn.pressed.connect(func(): SceneRouter.goto("howto"))
	settings_btn.pressed.connect(func(): SceneRouter.goto("settings"))
	quit_btn.pressed.connect(func(): get_tree().quit())
	change_btn.pressed.connect(_change_name)

func _refresh_name() -> void:
	name_label.text = "Playing as:  %s" % GameState.username
	portrait.texture = Characters.texture_for(GameState.character)

func _change_name() -> void:
	var dialog := AcceptDialog.new()
	dialog.title = "Change name"
	dialog.min_size = Vector2i(320, 120)
	var edit := LineEdit.new()
	edit.text = GameState.username
	edit.max_length = 20
	edit.custom_minimum_size = Vector2(280, 0)
	dialog.add_child(edit)
	add_child(dialog)
	dialog.popup_centered()
	edit.grab_focus()
	dialog.confirmed.connect(func():
		var n := edit.text.strip_edges()
		if n != "":
			GameState.username = n
			GameState.save_profile()
			_refresh_name()
		dialog.queue_free()
	)
