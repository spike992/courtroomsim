# network.py
import websocket
import threading
import json
from PySide6.QtCore import QObject, Signal

class NetworkSignals(QObject):
    message_received = Signal(dict)
    connected = Signal()

class NetworkClient:
    def __init__(self):
        self.signals = NetworkSignals()

        self.ws = websocket.WebSocketApp(
            "ws://127.0.0.1:8000/ws",
            on_open=self._on_open,
            on_message=self._on_message,
        )

    def _on_open(self, ws):
        self.signals.connected.emit()

    def _on_message(self, ws, msg):
        self.signals.message_received.emit(json.loads(msg))

    def start(self):
        t = threading.Thread(target=self.ws.run_forever, daemon=True)
        t.start()

    def send(self, msg_type, payload=None):
        self.ws.send(json.dumps({
            "type": msg_type,
            "payload": payload or {}
        }))