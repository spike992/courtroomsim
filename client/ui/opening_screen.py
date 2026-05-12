from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit, QPushButton


ROLE_HINTS = {
    "PLAINTIFF": "Present your case. Convince the judge the defendant is GUILTY.",
    "DEFENDANT": "Defend yourself. Convince the judge you are NOT GUILTY.",
    "JUDGE": "Listen carefully to both sides. You will decide the verdict.",
}

ROLE_COLORS = {
    "PLAINTIFF": "#ef4444",
    "DEFENDANT": "#22c55e",
    "JUDGE": "#3b82f6",
}


class OpeningScreen(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        phase_label = QLabel("Opening Statements")
        phase_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(phase_label)

        self.role_label = QLabel("")
        self.role_label.setStyleSheet("font-size: 13px; color: #9ca3af;")
        self.role_label.setWordWrap(True)
        layout.addWidget(self.role_label)

        input_label = QLabel("Your opening statement:")
        input_label.setStyleSheet("font-size: 13px; margin-top: 6px;")
        layout.addWidget(input_label)

        self.input = QTextEdit()
        self.input.setPlaceholderText("Write your opening statement here...")
        self.input.setMaximumHeight(140)
        layout.addWidget(self.input)

        self.submit = QPushButton("Submit Opening")
        layout.addWidget(self.submit)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("font-size: 12px; color: #6b7280;")
        layout.addWidget(self.status_label)

        log_label = QLabel("Submitted openings:")
        log_label.setStyleSheet("font-size: 13px; font-weight: bold; margin-top: 10px;")
        layout.addWidget(log_label)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setPlaceholderText("Waiting for players to submit their openings...")
        layout.addWidget(self.log)

    def set_role(self, role: str):
        color = ROLE_COLORS.get(role, "#e5e7eb")
        hint = ROLE_HINTS.get(role, "")
        self.role_label.setText(
            f'<span style="color:{color}; font-weight:bold;">{role}</span> — {hint}'
        )

    def add_opening(self, role: str, username: str, text: str):
        color = ROLE_COLORS.get(role, "#e5e7eb")
        self.log.append(
            f'<span style="color:{color}; font-weight:bold;">[{role}] {username}:</span>'
        )
        self.log.append(text)
        self.log.append('<span style="color:#374151;">──────────────────────</span>')

    def mark_submitted(self):
        self.submit.setEnabled(False)
        self.submit.setText("Submitted")
        self.input.setReadOnly(True)
        self.status_label.setText("Your opening has been submitted. Waiting for others...")

    def mark_all_submitted(self):
        self.status_label.setText("All openings received. Read them above — host can now advance the phase.")
        self.status_label.setStyleSheet("font-size: 12px; color: #22c55e;")
