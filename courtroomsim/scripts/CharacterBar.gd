extends HBoxContainer

@onready var judge_panel: CharacterPanel = $JudgePanel
@onready var plaintiff_panel: CharacterPanel = $PlaintiffPanel
@onready var defendant_panel: CharacterPanel = $DefendantPanel

func _ready() -> void:
	judge_panel.setup("JUDGE")
	plaintiff_panel.setup("PLAINTIFF")
	defendant_panel.setup("DEFENDANT")
	_refresh_from_state()
	NetworkManager.message_received.connect(_on_message)

func _refresh_from_state() -> void:
	for role in GameState.players_by_role:
		_panel_for(role).set_username(GameState.players_by_role[role])

func update_from_players(players: Array) -> void:
	judge_panel.set_username("—")
	plaintiff_panel.set_username("—")
	defendant_panel.set_username("—")
	var unassigned: Array[String] = []
	for p in players:
		var r = p.get("role")
		if r != null and r != "":
			_panel_for(r).set_username(p.get("username", "?"))
		else:
			unassigned.append(p.get("username", "?"))
	if not unassigned.is_empty():
		var waiting := ", ".join(unassigned)
		for panel in [judge_panel, plaintiff_panel, defendant_panel]:
			if panel.get_username() == "—":
				panel.set_username("(%s?)" % waiting)
				break

func pulse_role(role: String) -> void:
	_panel_for(role).pulse()

func set_active_role(role: String) -> void:
	for r in ["JUDGE", "PLAINTIFF", "DEFENDANT"]:
		_panel_for(r).set_active(r == role)

func _panel_for(role: String) -> CharacterPanel:
	match role:
		"JUDGE":     return judge_panel
		"PLAINTIFF": return plaintiff_panel
		_:           return defendant_panel

func _on_message(msg: Dictionary) -> void:
	var p: Dictionary = msg.get("payload", {})
	match msg.get("type", ""):
		"OPENING_POSTED", "EVIDENCE_REVEALED", "DEBATE_POSTED":
			pulse_role(p.get("role", ""))
