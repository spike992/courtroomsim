"""Two scripted bots (Prosecutor + Defendant) for a solo test match.

You play the Judge in the real client: create a room, take the Judge seat,
pick the case, ready up. The bots find your room, sit down, ready up, and
then play along as you press Next through the phases.

    python tools/fake_players.py                       # local server
    python tools/fake_players.py --url wss://.../ws    # another server
    python tools/fake_players.py --speed 2             # twice as fast

Lines are written for The Meridian Gallery Theft; on other cases the bots
still play, they just pick witnesses in pool order with generic lines.
"""
import argparse
import asyncio
import json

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

SCRIPT = {
    "PROSECUTOR": {
        "name": "Prosecutor Bot",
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
    def __init__(self, role, url, pace, room_box):
        self.role, self.url, self.pace, self.room_box = role, url, pace, room_box
        self.s = SCRIPT[role]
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
        while True:
            if self.room_box.get("id"):
                await self.send("JOIN_ROOM", {"room_id": self.room_box["id"], "username": self.s["name"]})
                return
            await self.send("LIST_ROOMS")
            await asyncio.sleep(1)

    async def sit_down(self):
        await self.send("SELECT_ROLE", {"role": self.role})
        await asyncio.sleep(0.3)
        await self.send("SET_READY", {"ready": True})

    async def on(self, t, p):
        if t == "ROOM_LIST" and not self.room_box.get("id"):
            open_rooms = [r for r in p.get("rooms", []) if r["count"] < 3 and not r["has_password"]]
            if open_rooms:
                self.room_box["id"] = open_rooms[0]["room_id"]
                self.log(f"joining room '{open_rooms[0]['name']}' hosted by {open_rooms[0]['host']}")
        elif t == "ROOM_JOINED":
            self.later(self.sit_down())
        elif t == "PLAYER_LIST_UPDATE":
            # back in the lobby after a rematch: sit down and ready up again
            if self.case_id and p.get("room_status") == "LOBBY":
                self.case_id = ""
                self.later(self.sit_down())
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
        elif t == "GAME_RESULT" and self.role == "PROSECUTOR":
            self.log(f"verdict: {p.get('verdict')} (truth: {p.get('truth')}, judge correct: {p.get('judge_correct')})")

    def lines(self, key):
        if self.case_id == MERIDIAN:
            return self.s[key]
        return [f"[{self.role.title()} {key}] (generic bot line)"]

    async def play_phase(self, phase):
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
    a = ap.parse_args()
    room_box = {}
    print(f"Bots connecting to {a.url}. Create a room in the game and take the Judge seat.", flush=True)
    await asyncio.gather(*(Bot(r, a.url, a.speed, room_box).run() for r in ("PROSECUTOR", "DEFENDANT")))


if __name__ == "__main__":
    asyncio.run(main())
