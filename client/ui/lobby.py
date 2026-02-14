from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QListWidget, QCheckBox
)
from PySide6.QtCore import Qt

class LobbyScreen(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignTop)

        title = QLabel("Lobby")
        title.setStyleSheet("font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        layout.addWidget(self.username_input)

        self.room_input = QLineEdit()
        self.room_input.setPlaceholderText("Room code (e.g. TEST)")
        layout.addWidget(self.room_input)

        self.join_btn = QPushButton("Join Room")
        layout.addWidget(self.join_btn)

        self.status = QLabel("Not connected")
        layout.addWidget(self.status)

        self.voice_toggle = QCheckBox("Voice chat")
        layout.addWidget(self.voice_toggle)

        self.player_list = QListWidget()
        layout.addWidget(self.player_list)

        self.judge_btn = QPushButton("Judge")
        self.plaintiff_btn = QPushButton("Plaintiff")
        self.defendant_btn = QPushButton("Defendant")

        layout.addWidget(self.judge_btn)
        layout.addWidget(self.plaintiff_btn)
        layout.addWidget(self.defendant_btn)

        self.start_btn = QPushButton("Start Game")
        self.start_btn.setEnabled(False)
        layout.addWidget(self.start_btn)

    def update_role_buttons(self, players, my_role=None):
        taken = {p.get("role") for p in players if p.get("role")}
        taken.discard(None)

        def style(btn, role_name):
            # locked, če je zasedena in ni moja
            locked = role_name in taken and my_role != role_name
            btn.setEnabled(not locked)

            if my_role == role_name:
                btn.setStyleSheet("font-weight: bold; border: 2px solid #e5e7eb;")
            else:
                btn.setStyleSheet("")

        style(self.judge_btn, "JUDGE")
        style(self.plaintiff_btn, "PLAINTIFF")
        style(self.defendant_btn, "DEFENDANT")

        # če si ti že izbral vlogo, jo označi (optional)
        # (to rabi, da main.py poda še moj_role spodaj)