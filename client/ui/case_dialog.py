from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit, QPushButton
from PySide6.QtCore import Qt

class CaseDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Case details")
        self.resize(700, 500)

        layout = QVBoxLayout(self)

        self.title = QLabel("")
        self.title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(self.title)

        self.text = QTextEdit()
        self.text.setReadOnly(True)
        self.text.setStyleSheet("font-family: Consolas; font-size: 12px;")
        layout.addWidget(self.text)

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn, alignment=Qt.AlignRight)

    def _fmt(self, obj, indent=0):
        pad = "  " * indent
        if isinstance(obj, dict):
            lines = []
            for k, v in obj.items():
                if isinstance(v, (dict, list)):
                    lines.append(f"{pad}- {k}:")
                    lines.extend(self._fmt(v, indent + 1))
                else:
                    lines.append(f"{pad}- {k}: {v}")
            return lines
        if isinstance(obj, list):
            lines = []
            for item in obj:
                if isinstance(item, (dict, list)):
                    lines.append(f"{pad}-")
                    lines.extend(self._fmt(item, indent + 1))
                else:
                    lines.append(f"{pad}- {item}")
            return lines
        return [f"{pad}{obj}"]

    def set_case(self, payload: dict):
        self.title.setText(payload.get("title", "Case"))

        public = payload.get("public_summary", {})
        private = payload.get("private")

        lines = ["PUBLIC SUMMARY"]
        lines.extend(self._fmt(public, 0))

        if private:
            lines += ["", "YOUR PRIVATE INFO"]
            lines.extend(self._fmt(private, 0))

        self.text.setPlainText("\n".join(lines))