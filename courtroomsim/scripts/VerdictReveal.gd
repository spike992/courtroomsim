extends Control
## Dramatic end-of-game reveal: verdict is stamped in, a pause, then the
## ground truth and the judge's score. Then rematch / lobby / menu.

@onready var verdict_label: Label = $Center/VBox/VerdictLabel
@onready var truth_row: VBoxContainer = $Center/VBox/TruthRow
@onready var truth_label: Label   = $Center/VBox/TruthRow/TruthLabel
@onready var score_label: Label   = $Center/VBox/ScoreLabel
@onready var expl_label: RichTextLabel = $Center/VBox/ExplLabel
@onready var buttons: VBoxContainer = $Center/VBox/Buttons
@onready var rotate_toggle: CheckButton = $Center/VBox/Buttons/RotateToggle
@onready var rematch_btn: Button  = $Center/VBox/Buttons/Row/RematchBtn
@onready var lobby_btn: Button    = $Center/VBox/Buttons/Row/LobbyBtn
@onready var menu_btn: Button     = $Center/VBox/Buttons/Row/MenuBtn

const GREEN := Color(0.133, 0.773, 0.369)
const RED := Color(0.937, 0.267, 0.267)

func _ready() -> void:
	truth_row.visible = false
	score_label.visible = false
	expl_label.visible = false
	buttons.visible = false

	rematch_btn.pressed.connect(func(): NetworkManager.send("REMATCH", {"rotate_roles": rotate_toggle.button_pressed}))
	lobby_btn.pressed.connect(func(): SceneRouter.goto("lobby"))
	menu_btn.pressed.connect(_on_menu)

	var r: Dictionary = GameState.game_result
	verdict_label.text = _nice(r.get("verdict", ""))
	verdict_label.add_theme_color_override("font_color", RED if r.get("verdict", "") == "GUILTY" else GREEN)

	_play_reveal(r)

func _play_reveal(r: Dictionary) -> void:
	await get_tree().create_timer(1.6).timeout
	truth_label.text = _nice(r.get("truth", ""))
	truth_label.add_theme_color_override("font_color", RED if r.get("truth", "") == "GUILTY" else GREEN)
	truth_row.visible = true

	await get_tree().create_timer(1.3).timeout
	var correct: bool = r.get("judge_correct", false)
	score_label.text = "The judge was RIGHT" if correct else "The judge was WRONG"
	score_label.add_theme_color_override("font_color", GREEN if correct else RED)
	score_label.visible = true

	var expl: String = str(r.get("truth_explanation", ""))
	if expl != "":
		expl_label.text = expl
		expl_label.visible = true

	await get_tree().create_timer(0.4).timeout
	rotate_toggle.visible = GameState.is_host
	rematch_btn.disabled = not GameState.is_host
	rematch_btn.text = "Rematch" if GameState.is_host else "Waiting for host..."
	buttons.visible = true

func _on_menu() -> void:
	NetworkManager.send("LEAVE_ROOM", {})
	GameState.role = ""
	GameState.room_code = ""
	GameState.is_host = false
	GameState.players_by_role.clear()
	GameState.last_player_list = {}
	GameState.game_result = {}
	SceneRouter.goto("menu")

func _nice(v: String) -> String:
	return v.replace("_", " ")
