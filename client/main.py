import sys
from PySide6.QtWidgets import QMainWindow
from app import create_app
from ui.opening_screen import OpeningScreen
from ui.evidence_screen import EvidenceScreen
from ui.debate_screen import DebateScreen
from ui.verdict_screen import VerdictScreen
from network import NetworkClient
from ui.lobby import LobbyScreen
from state import STATE
from PySide6.QtWidgets import QStackedWidget
from ui.role_reveal import RoleRevealScreen
from ui.case_screen import CaseScreen
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QDialogButtonBox
from ui.case_dialog import CaseDialog
from ui.game_result import GameResultScreen


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Court of Lies")
        self.resize(900, 600)
        self.stack = QStackedWidget()

        self.lobby = LobbyScreen()
        self.role_reveal = RoleRevealScreen()

        self.case_screen = CaseScreen()
        self.stack.addWidget(self.case_screen)
        self.stack.addWidget(self.lobby)
        self.stack.addWidget(self.role_reveal)
        self.stack.setCurrentWidget(self.lobby)
        self.setCentralWidget(self.stack)

        self.opening_screen = OpeningScreen()
        self.stack.addWidget(self.opening_screen)

        self.evidence_screen = EvidenceScreen()
        self.stack.addWidget(self.evidence_screen)

        self.debate_screen = DebateScreen()
        self.stack.addWidget(self.debate_screen)

        self.verdict_screen = VerdictScreen()
        self.stack.addWidget(self.verdict_screen)

        self.game_result = GameResultScreen()
        self.stack.addWidget(self.game_result)

        self.case_dialog = CaseDialog(self)

        tb = self.addToolBar("Game")
        self.case_action = QAction("Case", self)
        self.case_action.setEnabled(False)
        self.case_action.triggered.connect(self.show_case_details)
        tb.addAction(self.case_action)

        self.next_phase_action = QAction("Next Phase", self)
        self.next_phase_action.setVisible(False)
        self.next_phase_action.triggered.connect(self.advance_phase)
        tb.addAction(self.next_phase_action)

        self.questions_action = QAction("Questions", self)
        self.questions_action.setVisible(False)
        self.questions_action.triggered.connect(self.show_questions)
        tb.addAction(self.questions_action)

        self.net = NetworkClient()
        self._connect_signals()
        self.net.start()

    def _connect_signals(self):
        self.net.signals.connected.connect(self.on_connected)
        self.net.signals.message_received.connect(self.on_message)

        self.lobby.join_btn.clicked.connect(self.join_room)

        self.lobby.judge_btn.clicked.connect(
            lambda: self.select_role("JUDGE")
        )

        self.lobby.plaintiff_btn.clicked.connect(
            lambda: self.select_role("PLAINTIFF")
        )

        self.lobby.defendant_btn.clicked.connect(
            lambda: self.select_role("DEFENDANT")
        )
        self.lobby.voice_toggle.toggled.connect(self.set_voice_chat)
        self.lobby.start_btn.clicked.connect(self.start_game)
        self.opening_screen.submit.clicked.connect(self.submit_opening)
        self.evidence_screen.submit.clicked.connect(self.submit_evidence)
        self.debate_screen.submit.clicked.connect(self.submit_debate)
        self.verdict_screen.guilty_btn.clicked.connect(lambda: self.submit_verdict("GUILTY"))
        self.verdict_screen.not_guilty_btn.clicked.connect(lambda: self.submit_verdict("NOT_GUILTY"))

        self.game_result.back_btn.clicked.connect(self.return_to_lobby)

    def on_connected(self):
        self.lobby.status.setText("Connected to server")

    def start_game(self):
        self.net.send("START_GAME", {})

    def set_voice_chat(self, checked: bool):
        # samo host bo imel enabled toggle (spodaj v update)
        self.net.send("SET_VOICE_CHAT", {"enabled": checked})

    def select_role(self, role):
        STATE.role = role  # MVP (kasneje raje potrdi iz serverja)
        self.net.send("SELECT_ROLE", {"role": role})

    def show_case_details(self):
        if not STATE.case_payload:
            return
        self.case_dialog.set_case(STATE.case_payload)
        self.case_dialog.exec()

    def show_questions(self):
        if not STATE.questions_pool:
            return
        dlg = QDialog(self)
        dlg.setWindowTitle("Judge Questions")
        dlg.resize(520, 320)
        layout = QVBoxLayout(dlg)
        title = QLabel("Suggested questions for the defendant:")
        title.setStyleSheet("font-size: 13px; font-weight: bold; margin-bottom: 6px;")
        layout.addWidget(title)
        for q in STATE.questions_pool:
            lbl = QLabel(f"• {q}")
            lbl.setWordWrap(True)
            lbl.setStyleSheet("font-size: 12px; padding: 3px 0;")
            layout.addWidget(lbl)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(dlg.reject)
        layout.addWidget(buttons)
        dlg.exec()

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
    
    def advance_phase(self):
        self.net.send("ADVANCE_PHASE", {})

    def submit_opening(self):
        text = self.opening_screen.input.toPlainText().strip()
        if not text:
            return
        self.net.send("SUBMIT_OPENING", {"text": text})
        self.opening_screen.mark_submitted()

    def submit_debate(self):
        text = self.debate_screen.input.toPlainText().strip()
        if not text:
            return
        self.net.send("SUBMIT_DEBATE", {"text": text})
        self.debate_screen.clear_input()

    def submit_verdict(self, verdict: str):
        explanation = self.verdict_screen.input.toPlainText().strip()
        self.net.send("SUBMIT_VERDICT", {"verdict": verdict, "explanation": explanation})
        self.verdict_screen.mark_submitted(verdict)

    def return_to_lobby(self):
        # simple behavior: go to lobby view
        self.stack.setCurrentWidget(self.lobby)

    def submit_evidence(self):
        text = self.evidence_screen.input.toPlainText().strip()
        if not text:
            return
        self.net.send("SUBMIT_EVIDENCE", {"text": text})
        self.evidence_screen.clear_input()

    def on_message(self, msg):
        print("SERVER:", msg)

        if msg["type"] == "ROOM_JOINED":
            STATE.client_id = msg["payload"]["client_id"]
            self.lobby.status.setText(
                f"Joined room {msg['payload']['room_id']}"
            )

        #roles
        if msg["type"] == "PLAYER_LIST_UPDATE":
            self.lobby.player_list.clear()
            players = msg["payload"]["players"]
            host_id = msg["payload"].get("host_id")
            settings = msg["payload"].get("settings", {})
            enabled = settings.get("voice_chat_enabled", False)

            for p in msg["payload"]["players"]:
                role = p["role"] if p["role"] else "—"
                self.lobby.player_list.addItem(f"{p['username']} [{role}]")
                 # posodobi role gumbe

            self.lobby.update_role_buttons(players, my_role=STATE.role)

            i_am_host = (STATE.client_id == host_id)
            STATE.is_host = i_am_host

            self.lobby.start_btn.setVisible(i_am_host)
            # pokaži stanje vsem, spreminja lahko samo host
            self.lobby.voice_toggle.blockSignals(True)
            self.lobby.voice_toggle.setChecked(enabled)
            self.lobby.voice_toggle.blockSignals(False)
            self.lobby.voice_toggle.setEnabled(i_am_host)

            roles = {p["role"] for p in players if p["role"]}
            ready = (roles == {"JUDGE", "PLAINTIFF", "DEFENDANT"})
            self.lobby.start_btn.setEnabled(i_am_host and ready)


        if msg["type"] == "ROLE_ASSIGN":
            role = msg["payload"]["role"]
            STATE.role = role

            self.role_reveal.show_role(role)
            self.stack.setCurrentWidget(self.role_reveal)


        if msg["type"] == "CASE_ASSIGNED":
            STATE.case_payload = msg["payload"]
            STATE.questions_pool = msg["payload"].get("questions_pool", [])
            self.case_action.setEnabled(True)
            self.case_screen.set_case(msg["payload"])
            self.stack.setCurrentWidget(self.case_screen)

        if msg["type"] == "ALL_OPENINGS_SUBMITTED":
            self.opening_screen.mark_all_submitted()
            if STATE.role == "JUDGE":
                self.next_phase_action.setVisible(True)

        if msg["type"] == "PHASE_CHANGE":
            phase = msg["payload"]["phase"]
            self.questions_action.setVisible(False)
            if phase == "OPENING":
                self.next_phase_action.setVisible(False)
                self.opening_screen.set_role(STATE.role)
                self.stack.setCurrentWidget(self.opening_screen)
            elif phase == "EVIDENCE":
                self.evidence_screen.set_role(STATE.role)
                self.stack.setCurrentWidget(self.evidence_screen)
                self.next_phase_action.setVisible(STATE.role == "JUDGE")
            elif phase == "DEBATE":
                self.debate_screen.set_role(STATE.role)
                self.stack.setCurrentWidget(self.debate_screen)
                self.next_phase_action.setVisible(STATE.role == "JUDGE")
                self.questions_action.setVisible(STATE.role == "JUDGE" and bool(STATE.questions_pool))
            elif phase == "VERDICT":
                self.next_phase_action.setVisible(False)
                self.verdict_screen.set_role(STATE.role)
                self.stack.setCurrentWidget(self.verdict_screen)

        if msg["type"] == "OPENING_POSTED":
            role = msg["payload"]["role"]
            username = msg["payload"]["username"]
            text = msg["payload"]["text"]
            self.opening_screen.add_opening(role, username, text)
            # keep local copy for result summary
            STATE.openings[role] = text

        if msg["type"] == "EVIDENCE_REVEALED":
            role = msg["payload"]["role"]
            username = msg["payload"]["username"]
            text = msg["payload"]["text"]
            self.evidence_screen.add_evidence(role, username, text)
            # keep local copy for result summary
            STATE.evidence.append({"role": role, "username": username, "text": text})

        if msg["type"] == "DEBATE_POSTED":
            role = msg["payload"]["role"]
            username = msg["payload"]["username"]
            text = msg["payload"]["text"]
            self.debate_screen.add_post(role, username, text)

        if msg["type"] == "CHAT_EVENT":
            # generic chat messages — append to debate log for now
            role = msg["payload"].get("role")
            username = msg["payload"].get("username")
            text = msg["payload"].get("text")
            self.debate_screen.add_post(role or "", username or "", text or "")

        if msg["type"] == "GAME_RESULT":
            verdict = msg["payload"].get("verdict")
            explanation = msg["payload"].get("explanation", "")
            self.case_action.setEnabled(False)
            self.next_phase_action.setVisible(False)
            self.questions_action.setVisible(False)
            # populate result screen with extra data when available
            payload = msg["payload"].copy()
            # include openings/evidence if server kept them
            payload.setdefault("openings", getattr(STATE, "openings", {}))
            payload.setdefault("evidence", getattr(STATE, "evidence", []))
            self.game_result.set_result(payload)
            self.stack.setCurrentWidget(self.game_result)



if __name__ == "__main__":
    app = create_app()
    window = MainWindow()
    window.show()
    sys.exit(app.exec())