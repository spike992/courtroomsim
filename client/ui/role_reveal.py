from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt, QTimer

class RoleRevealScreen(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        self.label = QLabel("")
        self.label.setStyleSheet("""
            font-size: 36px;
            font-weight: bold;
        """)
        layout.addWidget(self.label)
        #QTimer.singleShot(3000, self.go_to_game)

    def show_role(self, role):
        if role == "JUDGE":
            color = "#3b82f6"
            text = "YOU ARE THE JUDGE"
        elif role == "PLAINTIFF":
            color = "#ef4444"
            text = "YOU ARE THE PLAINTIFF"
        else:
            color = "#22c55e"
            text = "YOU ARE THE DEFENDANT"

        self.label.setText(text)
        self.label.setStyleSheet(f"""
            font-size: 36px;
            font-weight: bold;
            color: {color};
        """)

    def go_to_game(self):
    # kasneje boš tukaj preklopil na GameScreen
        print("Starting game phase...")