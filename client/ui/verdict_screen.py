from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit, QPushButton, QHBoxLayout


ROLE_COLORS = {
    "PLAINTIFF": "#ef4444",
    "DEFENDANT": "#22c55e",
    "JUDGE": "#3b82f6",
}


class VerdictScreen(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        phase_label = QLabel("Verdict")
        phase_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(phase_label)

        self.role_label = QLabel("")
        self.role_label.setStyleSheet("font-size: 13px; color: #9ca3af;")
        self.role_label.setWordWrap(True)
        layout.addWidget(self.role_label)

        note = QLabel("Judge: select a verdict and optionally add a short justification.")
        note.setStyleSheet("font-size:13px; color:#6b7280;")
        layout.addWidget(note)

        self.input = QTextEdit()
        self.input.setPlaceholderText("Add a justification for the verdict (optional)...")
        self.input.setMaximumHeight(120)
        layout.addWidget(self.input)

        btn_row = QHBoxLayout()
        self.guilty_btn = QPushButton("GUILTY")
        self.not_guilty_btn = QPushButton("NOT GUILTY")
        btn_row.addWidget(self.guilty_btn)
        btn_row.addWidget(self.not_guilty_btn)
        layout.addLayout(btn_row)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("font-size: 12px; color: #6b7280;")
        layout.addWidget(self.status_label)

    def set_role(self, role: str):
        color = ROLE_COLORS.get(role, "#e5e7eb")
        self.role_label.setText(
            f'<span style="color:{color}; font-weight:bold;">{role}</span>'
        )
        # only judge can submit verdict
        enabled = (role == "JUDGE")
        self.input.setReadOnly(not enabled)
        self.guilty_btn.setEnabled(enabled)
        self.not_guilty_btn.setEnabled(enabled)

    def mark_submitted(self, verdict: str):
        self.guilty_btn.setEnabled(False)
        self.not_guilty_btn.setEnabled(False)
        self.status_label.setText(f"Verdict submitted: {verdict}")
