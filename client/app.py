# app.py
from PySide6.QtWidgets import QApplication
import sys

def create_app():
    app = QApplication(sys.argv)

    app.setStyle("Fusion")
    app.setStyleSheet("""
        QWidget {
            background-color: #0f172a;
            color: #e5e7eb;
            font-family: Segoe UI;
            font-size: 13px;
        }
        QPushButton {
            background-color: #1f2933;
            padding: 8px;
            border-radius: 6px;
        }
        QPushButton:hover {
            background-color: #374151;
        }
    """)

    return app