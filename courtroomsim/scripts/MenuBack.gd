extends Control
## Temporary placeholder behaviour: a single Back button returns to the menu.
## Play.gd (step 2) and Settings/HowTo (step 5) replace these screens.

func _ready() -> void:
	$Center/VBox/BackBtn.pressed.connect(func(): SceneRouter.goto("menu"))
