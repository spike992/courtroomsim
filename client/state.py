# state.py
class ClientState:
    def __init__(self):
        self.client_id = None
        self.role = None
        self.phase = None
        self.public_case = None

STATE = ClientState()