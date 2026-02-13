from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QListWidget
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

        self.player_list = QListWidget()
        layout.addWidget(self.player_list)
        
        self.judge_btn = QPushButton("Judge")
        self.plaintiff_btn = QPushButton("Plaintiff")
        self.defendant_btn = QPushButton("Defendant")

        layout.addWidget(self.judge_btn)
        layout.addWidget(self.plaintiff_btn)
        layout.addWidget(self.defendant_btn)