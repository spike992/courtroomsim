from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit, QPushButton


class GameResultScreen(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        title = QLabel("Game Result")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(title)

        self.verdict_label = QLabel("")
        self.verdict_label.setStyleSheet("font-size: 16px; color: #111827;")
        layout.addWidget(self.verdict_label)

        self.explanation = QTextEdit()
        self.explanation.setReadOnly(True)
        layout.addWidget(self.explanation)

        self.summary = QTextEdit()
        self.summary.setReadOnly(True)
        layout.addWidget(self.summary)

        self.back_btn = QPushButton("Back to Lobby")
        layout.addWidget(self.back_btn)

    def set_result(self, payload: dict):
        verdict = payload.get("verdict", "")
        explanation = payload.get("explanation", "")
        self.verdict_label.setText(f"Verdict: {verdict}")
        self.explanation.setPlainText(f"Judge explanation:\n{explanation}")

        # optional: show openings/evidence if present in payload
        parts = []
        openings = payload.get("openings") or {}
        if openings:
            parts.append("Openings:\n")
            for role, text in openings.items():
                parts.append(f"[{role}] {text}\n")

        evidence = payload.get("evidence") or []
        if evidence:
            parts.append("\nEvidence:\n")
            for e in evidence:
                parts.append(f"[{e.get('role')}] {e.get('username')}: {e.get('text')}\n")

        self.summary.setPlainText("".join(parts) if parts else "No additional summary available.")
