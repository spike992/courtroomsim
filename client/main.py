import sys
from PySide6.QtWidgets import QMainWindow
from app import create_app
from network import NetworkClient
from ui.lobby import LobbyScreen

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Court of Lies")
        self.resize(900, 600)

        self.lobby = LobbyScreen()
        self.setCentralWidget(self.lobby)

        self.net = NetworkClient()
        self._connect_signals()
        self.net.start()

    def _connect_signals(self):
        self.net.signals.connected.connect(self.on_connected)
        self.net.signals.message_received.connect(self.on_message)

        self.lobby.join_btn.clicked.connect(self.join_room)

    def on_connected(self):
        self.lobby.status.setText("Connected to server")

    def join_room(self):
        username = self.lobby.username_input.text().strip()
        room = self.lobby.room_input.text().strip()

        if not username or not room:
            self.lobby.status.setText("Enter username and room code")
            return

        self.lobby.status.setText(f"Joining room {room} as {username}...")

        self.net.send("JOIN_ROOM", {
            "room_code": room,
            "username": username
        })


    def on_message(self, msg):
        print("SERVER:", msg)

        if msg["type"] == "ROOM_JOINED":
            self.lobby.status.setText(
                f"Joined room {msg['payload']['room_id']}"
            )

        if msg["type"] == "PLAYER_LIST_UPDATE":
            self.lobby.player_list.clear()
            for p in msg["payload"]["players"]:
                self.lobby.player_list.addItem(p["username"])
                
if __name__ == "__main__":
    app = create_app()
    window = MainWindow()
    window.show()
    sys.exit(app.exec())