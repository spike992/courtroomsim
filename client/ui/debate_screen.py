from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit, QPushButton


ROLE_HINTS = {
    "PLAINTIFF": "Make your arguments and respond to the defendant.",
    "DEFENDANT": "Counter the plaintiff's arguments and defend your innocence.",
    "JUDGE": "Listen to both sides. You may not post debate arguments.",
}

ROLE_COLORS = {
    "PLAINTIFF": "#ef4444",
    "DEFENDANT": "#22c55e",
    "JUDGE": "#3b82f6",
}


class DebateScreen(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        phase_label = QLabel("Debate Phase")
        phase_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(phase_label)

        self.role_label = QLabel("")
        self.role_label.setStyleSheet("font-size: 13px; color: #9ca3af;")
        self.role_label.setWordWrap(True)
        layout.addWidget(self.role_label)

        input_label = QLabel("Post your debate argument:")
        input_label.setStyleSheet("font-size: 13px; margin-top: 6px;")
        layout.addWidget(input_label)

        self.input = QTextEdit()
        self.input.setPlaceholderText("Write your debate message here...")
        self.input.setMaximumHeight(140)
        layout.addWidget(self.input)

        self.submit = QPushButton("Post Debate Message")
        layout.addWidget(self.submit)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("font-size: 12px; color: #6b7280;")
        layout.addWidget(self.status_label)

        log_label = QLabel("Debate log:")
        log_label.setStyleSheet("font-size: 13px; font-weight: bold; margin-top: 10px;")
        layout.addWidget(log_label)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setPlaceholderText("No debate posts yet...")
        layout.addWidget(self.log)

    def set_role(self, role: str):
        color = ROLE_COLORS.get(role, "#e5e7eb")
        hint = ROLE_HINTS.get(role, "")
        self.role_label.setText(
            f'<span style="color:{color}; font-weight:bold;">{role}</span> — {hint}'
        )
        # judges should not be able to post debate messages
        if role == "JUDGE":
            self.input.setReadOnly(True)
            self.submit.setEnabled(False)
        else:
            self.input.setReadOnly(False)
            self.submit.setEnabled(True)

    def add_post(self, role: str, username: str, text: str):
        color = ROLE_COLORS.get(role, "#e5e7eb")
        self.log.append(
            f'<span style="color:{color}; font-weight:bold;">[{role}] {username}:</span>'
        )
        self.log.append(text)
        self.log.append('<span style="color:#374151;">──────────────────────</span>')

    def clear_input(self):
        self.input.clear()
