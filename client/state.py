# state.py
class ClientState:
    def __init__(self):
        self.client_id = None
        self.role = None
        self.phase = None
        self.public_case = None
        self.case_payload = None
        self.is_host = False
        self.openings = {}
        self.evidence = []
        self.questions_pool = []

STATE = ClientState()