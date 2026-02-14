from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit
from PySide6.QtCore import Qt

class CaseScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignTop)

        self.title = QLabel("")
        self.title.setStyleSheet("font-size: 22px; font-weight: bold;")
        layout.addWidget(self.title)

        self.text = QTextEdit()
        self.text.setReadOnly(True)
        layout.addWidget(self.text)
        self.text.setStyleSheet("font-family: Consolas; font-size: 12px;")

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

        lines = []
        lines.append("PUBLIC SUMMARY")
        lines.extend(self._fmt(public, 0))

        if private:
            lines.append("")
            lines.append("YOUR PRIVATE INFO")
            lines.extend(self._fmt(private, 0))

        self.text.setPlainText("\n".join(lines))