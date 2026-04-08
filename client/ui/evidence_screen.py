from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit, QPushButton, QFrame
from PySide6.QtCore import Qt


ROLE_COLORS = {
    "PLAINTIFF": "#ef4444",
    "DEFENDANT": "#22c55e",
    "JUDGE": "#3b82f6",
}

ROLE_HINTS = {
    "PLAINTIFF": "Present your evidence against the defendant.",
    "DEFENDANT": "Present your alibi and counter-evidence.",
    "JUDGE": "Review the evidence carefully. You cannot submit evidence.",
}


class EvidenceScreen(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        phase_label = QLabel("Evidence Phase")
        phase_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(phase_label)

        self.role_label = QLabel("")
        self.role_label.setStyleSheet("font-size: 13px; color: #9ca3af;")
        self.role_label.setWordWrap(True)
        layout.addWidget(self.role_label)

        # Input area (hidden for judge)
        self.input_frame = QFrame()
        input_layout = QVBoxLayout(self.input_frame)
        input_layout.setContentsMargins(0, 0, 0, 0)

        input_label = QLabel("Submit evidence:")
        input_label.setStyleSheet("font-size: 13px; margin-top: 6px;")
        input_layout.addWidget(input_label)

        self.input = QTextEdit()
        self.input.setPlaceholderText("Describe your evidence or alibi...")
        self.input.setMaximumHeight(100)
        input_layout.addWidget(self.input)

        self.submit = QPushButton("Submit Evidence")
        input_layout.addWidget(self.submit)

        layout.addWidget(self.input_frame)

        # Evidence log
        log_label = QLabel("Revealed evidence:")
        log_label.setStyleSheet("font-size: 13px; font-weight: bold; margin-top: 10px;")
        layout.addWidget(log_label)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setPlaceholderText("No evidence submitted yet...")
        layout.addWidget(self.log)

    def set_role(self, role: str):
        color = ROLE_COLORS.get(role, "#e5e7eb")
        hint = ROLE_HINTS.get(role, "")
        self.role_label.setText(
            f'<span style="color:{color}; font-weight:bold;">{role}</span> — {hint}'
        )
        if role == "JUDGE":
            self.input_frame.setVisible(False)

    def add_evidence(self, role: str, username: str, text: str):
        color = ROLE_COLORS.get(role, "#e5e7eb")
        self.log.append(
            f'<span style="color:{color}; font-weight:bold;">[{role}] {username}:</span>'
        )
        self.log.append(text)
        self.log.append('<span style="color:#374151;">──────────────────────</span>')

    def clear_input(self):
        self.input.clear()
