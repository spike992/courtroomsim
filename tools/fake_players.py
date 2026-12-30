"""Two scripted bots for a solo test match.

By default you play the Judge in the real client: create a room, take the Judge
seat, pick the case, ready up. The bots find your room, sit down as Prosecutor
and Defendant, ready up, and then play along as you press Next.

    python tools/fake_players.py                       # local server
    python tools/fake_players.py --url wss://.../ws    # another server
    python tools/fake_players.py --speed 2             # twice as fast
    python tools/fake_players.py --me DEFENDANT        # you take another seat, a bot judges
    python tools/fake_players.py --host                # a bot opens the room "Bot Court" and starts;
                                                       # you join it from the public docket
    python tools/fake_players.py --host --rematch      # ...and asks for a rematch after the verdict
    python tools/fake_players.py --host --rematch --rotate   # ...with new roles
    python tools/fake_players.py --room QWERT          # join the room with this code, not the first open one
    python tools/fake_players.py --restless            # one bot keeps leaving the lobby and coming back
    python tools/fake_players.py --leave 2             # one bot hangs up 2 s after the trial starts

Lines are written for The Meridian Gallery Theft; on other cases the bots
still play, they just pick witnesses in pool order with generic lines.
"""
import argparse
import asyncio
import json
import random

import aiohttp

# wss:// with an up-to-date certificate list: some Windows Python installs pick
# an expired root from the system store and refuse Railway's (valid) certificate
try:
    import ssl
    import certifi
    SSL_CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    SSL_CTX = None   # pip install certifi if wss:// fails with CERTIFICATE_VERIFY_FAILED

MERIDIAN = "THEFT_002_MERIDIAN"

BRIEFING = 20.5      # the server wants everyone to read for 20 seconds, whatever --speed says

SCRIPT = {
    "JUDGE": {"name": "Judge Bot", "look": 0},
    "PROSECUTOR": {
        "name": "Prosecutor Bot",
        "look": 2,
        "opening": [
            "Your Honor, at 20:35 Elena R. walks out claiming a migraine. Six minutes later her credentials switch the alarm off. "
            "She knew the building, she knew the system, and she was drowning in debt. The log doesn't get headaches."
        ],
        # evidence card id -> what the bot says while presenting it (first ones listed are presented first)
        "evidence": {
            "E1_KEYPAD_LOG": "Her credentials switched the alarm off at 20:41 and back on at 21:16. The log doesn't get migraines.",
            "E3_SIGN_OUT_SHEET": "She signs out at 20:35, and six minutes later the alarm is down. That's not a headache, that's a schedule.",
        },
        # (witness id, [question ids to ask, in order])
        "witnesses": [("W05", ["W05_Q2", "W05_Q3"]), ("W13", ["W13_Q1", "W13_Q3"]), ("W09", ["W09_Q1", "W09_Q2"])],
        "debate": [
            "The new system works from a phone. Elena registered hers, and she asked how it worked off-site. She didn't need to be in the building.",
            "The defense wants you to chase the curator. The log names one person, and it isn't him.",
        ],
    },
    "DEFENDANT": {
        "name": "Defense Bot",
        "look": 1,
        "opening": [
            "I left sick, I got in a cab, and I was across town while that painting walked out the back door. "
            "My card has been on a desk where anyone could copy it. I never got the new code. Victor did."
        ],
        "evidence": {
            "E4_TAXI_RECEIPT": "I was in a cab from 20:38 to 21:04. Hard to steal a painting from the back seat of a taxi.",
            "E5_INSURANCE": "Somebody tripled the insurance six weeks before the gala. It wasn't me. Ask who signs the policies.",
        },
        "witnesses": [("W03", ["W03_Q1", "W03_Q3"]), ("W12", ["W12_Q1", "W12_Q2"]), ("W17", ["W17_Q1", "W17_Q3"])],
        "debate": [
            "The taxi driver says I never touched my phone. A portal log can be faked; a man watching me in his mirror can't.",
            "A man in a dark coat carried a flat case into the alley at 21:05. I was in a cab. Victor was 'checking on the caterers'.",
        ],
    },
}


class Bot:
    def __init__(self, role, url, pace, room_box, opens=False, rematch=False, rotate=False, restless=False, leave=None):
        self.role, self.url, self.pace, self.room_box = role, url, pace, room_box
        self.opens, self.rematch, self.rotate, self.restless, self.leave = opens, rematch, rotate, restless, leave
        self.s = SCRIPT[role]
        self.name = self.s["name"]
        self.me = {"username": self.name, "appearance": {"preset": self.s["look"]}}
        self.id = ""
        self.players = []
        self.is_host = False
        self.in_lobby = False
        self.starting = False
        self.step = 0           # judge: counts the turns, so a late Next can't skip one
        self.answers = 0
        self.case_id = ""
        self.pool = []
        self.hand = []          # evidence cards dealt to this bot
        self.presented = set()  # every card already in the court record
        self.taken = set()
        self.calls = 0
        self.ws = None
        self.tasks = set()

    def log(self, *a):
        print(f"[{self.role[:3]}]", *a, flush=True)

    async def send(self, t, p=None):
        if not self.ws.closed:       # a bot that hung up has nothing more to say
            await self.ws.send_str(json.dumps({"type": t, "payload": p or {}}))

    async def wait(self, seconds):
        await asyncio.sleep(seconds / self.pace)

    def later(self, coro):
        t = asyncio.create_task(coro)
        self.tasks.add(t)
        t.add_done_callback(self.tasks.discard)

    async def run(self):
        async with aiohttp.ClientSession() as session:
            async with session.ws_connect(self.url, max_msg_size=0, ssl=SSL_CTX) as ws:
                self.ws = ws
                self.later(self.find_room())
                async for msg in ws:
                    if msg.type != aiohttp.WSMsgType.TEXT:
                        continue   # voice frames
                    data = json.loads(msg.data)
                    await self.on(data.get("type"), data.get("payload") or {})

    async def find_room(self):
        if self.opens:
            await self.send("CREATE_ROOM", {**self.me, "name": "Bot Court", "password": "", "is_public": True})
            return
        while True:
            if self.room_box.get("id"):
                await self.send("JOIN_ROOM", {**self.me, "room_id": self.room_box["id"]})
                return
            await self.send("LIST_ROOMS")
            await asyncio.sleep(1)

    async def sit_down(self):
        await asyncio.sleep(random.uniform(0.6, 1.2))
        mine = next((p for p in self.players if p["id"] == self.id), {})
        if not mine.get("role"):                     # a rematch keeps (or rotates) the seats
            taken = {p["role"] for p in self.players if p.get("role")}
            free = [self.role] + [r for r in SCRIPT if r != self.role]
            await self.send("SELECT_ROLE", {"role": next(r for r in free if r not in taken)})
        await asyncio.sleep(random.uniform(0.6, 1.2))
        await self.send("SET_READY", {"ready": True})

    # --- a bot that hosts ---

    async def start_trial(self):
        await self.wait(3)
        if self.in_lobby and len(self.players) == 3 and all(p["ready"] and p["role"] for p in self.players):
            self.log("starts the trial")
            await self.send("START_GAME")
        self.starting = False

    async def ask_rematch(self):
        await self.wait(12)
        self.log("asks for a rematch")
        await self.send("REMATCH", {"rotate_roles": self.rotate})

    # --- bots that don't stay ---

    async def wander(self):
        while True:
            await asyncio.sleep(random.uniform(1.0, 7.0))
            if not self.in_lobby:
                return
            self.log("leaves the lobby")
            await self.send("LEAVE_ROOM")
            self.in_lobby = False
            await asyncio.sleep(random.uniform(0.5, 4.0))
            await self.send("JOIN_ROOM", {**self.me, "room_id": self.room_box["id"]})
            return                                   # ROOM_JOINED starts the next round

    async def hang_up(self):
        await asyncio.sleep(self.leave)
        self.log("hangs up")
        await self.ws.close()

    # --- a bot that judges ---

    async def next_turn(self, seconds):
        """Press Next in a while, unless the trial has moved on by then."""
        self.step += 1
        step = self.step
        await self.wait(seconds)
        if step == self.step:
            await self.send("ADVANCE_PHASE")

    async def judge(self, t, p):
        if t == "PHASE_CHANGE":
            phase = p.get("phase")
            if phase == "BRIEFING":
                await asyncio.sleep(BRIEFING)
                await self.send("ADVANCE_PHASE")
            elif phase == "DEBATE":
                await self.next_turn(45)
            elif phase == "VERDICT":
                await self.wait(5)
                await self.send("SUBMIT_VERDICT", {"verdict": random.choice(["GUILTY", "NOT_GUILTY"]),
                                                   "explanation": "The bot has spoken."})
        elif t == "ALL_OPENINGS_SUBMITTED":
            await self.next_turn(4)
        elif t in ("EVIDENCE_TURN", "WITNESS_TURN"):
            self.answers = 0
            await self.next_turn(90)                 # nobody is doing anything: go on
        elif t == "EVIDENCE_CLOSED":
            await self.next_turn(3)
        elif t == "WITNESS_RESPONSE":
            self.answers += 1
            if self.answers >= 2:
                await self.next_turn(5)

    async def on(self, t, p):
        if t == "ROOM_LIST" and not self.room_box.get("id"):
            open_rooms = [r for r in p.get("rooms", []) if r["count"] < 3 and not r["has_password"]]
            if open_rooms:
                self.room_box["id"] = open_rooms[0]["room_id"]
                self.log(f"joining room '{open_rooms[0]['name']}' hosted by {open_rooms[0]['host']}")
        elif t == "CONNECT_OK":
            self.id = p.get("client_id", "")
        elif t == "ROOM_JOINED":
            self.in_lobby = True
            if self.opens:
                self.room_box["id"] = p.get("room_id")
                self.log(f"opened 'Bot Court', room code {p.get('room_id')}")
            self.later(self.sit_down())
            if self.restless:
                self.later(self.wander())
        elif t == "PLAYER_LIST_UPDATE":
            self.players = p.get("players", [])
            self.in_lobby = p.get("room_status") == "LOBBY"
            self.is_host = p.get("host_id") == self.id
            # back in the lobby after a rematch: sit down and ready up again
            if self.case_id and self.in_lobby:
                self.case_id = ""
                self.later(self.sit_down())
            if self.is_host and self.in_lobby and not self.starting and len(self.players) == 3 \
                    and all(q["ready"] and q["role"] for q in self.players):
                self.starting = True
                self.later(self.start_trial())
        elif t == "ROLE_ASSIGN":
            self.role = p.get("role", self.role)     # may have changed with a rematch
            self.s = SCRIPT[self.role]
            self.in_lobby = False
            if self.leave is not None:
                self.later(self.hang_up())
        elif t == "CASE_ASSIGNED":
            case = p.get("case", p)
            self.case_id = case.get("case_id", "")
            self.pool = [w["id"] for w in case.get("witness_pool", [])]
            self.hand = case.get("evidence", [])
            self.presented = set()
            self.taken, self.calls = set(), 0
            self.log(f"case: {case.get('title')}")
        elif t == "PHASE_CHANGE":
            self.log("phase ->", p.get("phase"))
            self.later(self.play_phase(p.get("phase")))
        elif t == "EVIDENCE_TURN":
            if p.get("turn") == self.role:
                self.later(self.present_evidence())
        elif t == "EVIDENCE_PRESENTED":
            self.presented.add(p["evidence"]["id"])
        elif t == "WITNESS_TURN":
            if p.get("turn") == self.role:
                self.later(self.call_witness())
        elif t == "WITNESS_CALLED":
            self.taken.add(p["witness_id"])
            if p.get("role") == self.role:
                self.later(self.ask(p))
        elif t == "WITNESS_RESPONSE" and p.get("role") == self.role:
            self.log(f"{p.get('witness_name')}: {p.get('response_text')}")
        elif t == "ERROR":
            self.log("ERROR", p.get("reason"))
        elif t == "GAME_RESULT":
            if self.role == "PROSECUTOR":
                self.log(f"verdict: {p.get('verdict')} (truth: {p.get('truth')}, judge correct: {p.get('judge_correct')})")
            if self.rematch and self.is_host:
                self.later(self.ask_rematch())
        if self.role == "JUDGE" and self.case_id:
            self.later(self.judge(t, p))

    def lines(self, key):
        if self.case_id == MERIDIAN:
            return self.s[key]
        return [f"[{self.role.title()} {key}] (generic bot line)"]

    async def play_phase(self, phase):
        if self.role == "JUDGE":
            return
        # the prosecution speaks first, the defense a few seconds later
        lag = 0 if self.role == "PROSECUTOR" else 6
        if phase == "OPENING":
            await self.wait(4 + lag)
            await self.send("SUBMIT_OPENING", {"text": self.lines("opening")[0]})
        elif phase == "DEBATE":
            await self.wait(4 + lag)
            for line in self.lines("debate"):
                await self.send("SUBMIT_DEBATE", {"text": line})
                await self.wait(12)

    async def present_evidence(self):
        """On its evidence turn: show one card, explain it, then step down.
        The judge's Next moves the turn on."""
        scripted = self.s["evidence"] if self.case_id == MERIDIAN else {}
        free = [c for c in self.hand if c["id"] not in self.presented]
        # scripted cards first (in script order), then whatever is left
        free.sort(key=lambda c: list(scripted).index(c["id"]) if c["id"] in scripted else len(scripted))
        if not free:
            return
        card = free[0]
        await self.wait(4)
        self.log(f"presents {card['name']}")
        await self.send("PRESENT_EVIDENCE", {"evidence_id": card["id"]})
        await self.wait(4)
        line = scripted.get(card["id"]) or f"Look closely at the {card['name']}. {card['description']}"
        await self.send("EXPLAIN_EVIDENCE", {"text": line})
        await self.wait(10)
        await self.send("END_PRESENTATION")

    def next_pick(self):
        plan = self.s["witnesses"] if self.case_id == MERIDIAN else []
        for wid, qids in plan[self.calls:]:
            if wid not in self.taken:
                return wid, qids
        for wid in self.pool:
            if wid not in self.taken:
                return wid, []
        return None, []

    async def call_witness(self):
        await self.wait(4)
        wid, qids = self.next_pick()
        self.calls += 1
        if wid:
            self._qids = qids
            await self.send("CALL_WITNESS", {"witness_id": wid})

    async def ask(self, called):
        qids = getattr(self, "_qids", []) or [q["id"] for q in called["questions"]]
        for qid in qids[:called.get("max_questions", 2)]:
            await self.wait(5)
            await self.send("ASK_WITNESS", {"question_id": qid})


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="ws://127.0.0.1:8000/ws")
    ap.add_argument("--speed", type=float, default=1.0, help="higher = bots act faster")
    ap.add_argument("--me", default="JUDGE", type=str.upper, choices=["JUDGE", "PROSECUTOR", "DEFENDANT"], help="the seat left for you")
    ap.add_argument("--room", metavar="CODE", help="join the room with this code instead of the first open one")
    ap.add_argument("--host", action="store_true", help="a bot opens the room and starts the trial")
    ap.add_argument("--rematch", action="store_true", help="the hosting bot asks for a rematch after every verdict")
    ap.add_argument("--rotate", action="store_true", help="...with rotated roles")
    ap.add_argument("--restless", action="store_true", help="one bot keeps leaving the lobby and coming back")
    ap.add_argument("--leave", type=float, metavar="SECONDS", help="one bot hangs up this long after the trial starts")
    a = ap.parse_args()
    room_box = {"id": a.room} if a.room else {}
    first, second = [r for r in ("PROSECUTOR", "DEFENDANT", "JUDGE") if r != a.me]
    if a.host:
        print(f"Bots connecting to {a.url}. Join 'Bot Court' from the public docket and take the {a.me.title()} seat.", flush=True)
    else:
        print(f"Bots connecting to {a.url}. Create a room in the game and take the {a.me.title()} seat.", flush=True)
    await asyncio.gather(
        Bot(first, a.url, a.speed, room_box, opens=a.host, rematch=a.rematch, rotate=a.rotate).run(),
        Bot(second, a.url, a.speed, room_box, restless=a.restless, leave=a.leave).run())


if __name__ == "__main__":
    asyncio.run(main())
