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
        self.verdict_label.setStyleSheet("font-size: 16px;")
        self.verdict_label.setWordWrap(True)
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
        truth = payload.get("truth", "")
        judge_correct = payload.get("judge_correct")

        verdict_color = "#ef4444" if verdict == "GUILTY" else "#22c55e"
        verdict_html = f'Verdict: <span style="color:{verdict_color}; font-weight:bold;">{verdict}</span>'

        if judge_correct is not None:
            if judge_correct:
                correct_html = ' — <span style="color:#22c55e; font-weight:bold;">Judge was CORRECT</span>'
            else:
                correct_html = f' — <span style="color:#ef4444; font-weight:bold;">Judge was WRONG</span> <span style="color:#9ca3af;">(truth: {truth})</span>'
            verdict_html += correct_html

        self.verdict_label.setText(verdict_html)

        explanation_parts = [f"Judge explanation:\n{explanation}"]
        if truth and judge_correct is not None:
            explanation_parts.append(f"\nActual truth: {truth}")
            truth_explanation = payload.get("truth_explanation", "")
            if truth_explanation:
                explanation_parts.append(f"\n{truth_explanation}")
        self.explanation.setPlainText("\n".join(explanation_parts))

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
