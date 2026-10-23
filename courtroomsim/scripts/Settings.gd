extends Control
## Settings: audio bus volumes, fullscreen, and server URL override.

@onready var master_slider: HSlider = $Center/VBox/Master/Slider
@onready var master_val: Label      = $Center/VBox/Master/Val
@onready var music_slider: HSlider  = $Center/VBox/Music/Slider
@onready var music_val: Label       = $Center/VBox/Music/Val
@onready var sfx_slider: HSlider    = $Center/VBox/Sfx/Slider
@onready var sfx_val: Label         = $Center/VBox/Sfx/Val
@onready var fullscreen_check: CheckButton = $Center/VBox/FullscreenCheck
@onready var url_input: LineEdit    = $Center/VBox/UrlInput
@onready var status: Label          = $Center/VBox/Status
@onready var save_btn: Button       = $Center/VBox/Row/SaveBtn
@onready var back_btn: Button       = $Center/VBox/Row/BackBtn

func _ready() -> void:
	_init_slider(master_slider, master_val, AppConfig.master, "Master")
	_init_slider(music_slider, music_val, AppConfig.music, "Music")
	_init_slider(sfx_slider, sfx_val, AppConfig.sfx, "SFX")
	fullscreen_check.button_pressed = AppConfig.fullscreen
	url_input.text = AppConfig.server_url

	fullscreen_check.toggled.connect(func(on):
		AppConfig.fullscreen = on
		AppConfig.apply_fullscreen()
	)
	save_btn.pressed.connect(_on_save)
	back_btn.pressed.connect(func():
		_persist()
		SceneRouter.goto("menu")
	)

func _init_slider(slider: HSlider, val: Label, value: float, bus: String) -> void:
	slider.min_value = 0
	slider.max_value = 100
	slider.step = 1
	slider.value = round(value * 100.0)
	val.text = "%d%%" % int(slider.value)
	slider.value_changed.connect(func(v):
		val.text = "%d%%" % int(v)
		var lin: float = v / 100.0
		match bus:
			"Master": AppConfig.master = lin
			"Music": AppConfig.music = lin
			"SFX": AppConfig.sfx = lin
		AppConfig.apply_audio()
	)

func _persist() -> void:
	AppConfig.server_url = url_input.text.strip_edges()
	AppConfig.save_settings()

func _on_save() -> void:
	_persist()
	status.text = "Saved. (Server URL applies on next connect.)"
