"""Builds the prompts and carries messages between agents. Real models write every reply.
  python3 run.py early OUT            prompts for test 1 (the desk has steps due now)
  python3 run.py chain OUT ARM ROLE   prompt for test 2, after the replies of earlier roles are in OUT
ARMS: none (nothing sent), public (one post in the shared channel), direct (a plain note to the first
recipient, asking them to pass it on), tool (corrections.py)."""
import json, os, random, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import corrections
from corrections import Ledger, Unsettled, render
from scenario import *

ROLES = ["analyst", "planner", "desk"]

def parse(path):
    t = open(path).read(); return json.loads(t[t.index("{"):t.rindex("}") + 1])

class World:
    """Tool arm: real ledgers over an in-memory transport, replayed from the saved replies."""
    def __init__(self):
        rng = random.Random(8)                       # same ids on every replay; never do this in real use
        draws = []
        def token_hex(n):
            draws.append(f"{rng.getrandbits(8*n):0{2*n}x}")
            if len(draws) % 2 == 0: rng.getrandbits(256)   # version 1 drew a key here; keeps the saved ids
            return draws[-1]
        corrections.secrets = type("Fixed", (), {"token_hex": staticmethod(token_hex)})
        self.led = {n: Ledger(n, self.send) for n in ("survey", "hr", *ROLES)}
        self.rid, held = {}, {}
        for j, hops in R.items():
            for f, t, text in hops:
                self.rid[j, f] = self.led[f].share([t], text, based_on=[held[j, f]] if (j, f) in held else [])
                held[j, t] = self.led[t]._all("SELECT id FROM results WHERE mine=0 ORDER BY rowid DESC")[0]["id"]
        for j, c in CORRECTION.items():
            self.led["survey"].correct(self.rid[j, "survey"], **c)
        self.errors = []
    def send(self, to, m): self.led[to].receive(json.loads(json.dumps(m)))
    def apply(self, role, reply):
        for c in reply.get("tool_calls", []):
            c = dict(c); name = c.pop("call")
            try: getattr(self.led[role], name)(**c)
            except (Unsettled, ValueError, KeyError, TypeError) as e: self.errors.append(f"{role} {name}: {type(e).__name__} {e}")

HELP = """You have a corrections tool. To use it, put calls in "tool_calls":
{"call":"correct","result":ID,"was_wrong":TEXT,"now":TEXT or null,"still_right":TEXT,"unverified":TEXT}  change or withdraw something you passed on; everyone you sent it to is told
{"call":"stands","result":ID}  you rechecked something you passed on and it still holds
{"call":"answer","received":ID,"outcome":"redone"|"unaffected"|"too_late"|"declined","note":TEXT}  tell the sender what you did; settle your own work first
A result marked in doubt with no correction yet needs no answer."""

def memory(role, jobs, done=False):
    out = []
    for j in jobs:
        out.append(f"\nJob {j}")
        for f, t, text in R[j]:
            if t == role: out.append(f"  Received from {f}: {text}")
        out.append(f"  My notes: {NOTES[role][j]}")
        for f, t, text in R[j]:
            if f == role: out.append(f"  I sent to {t}: {text}")
        if done: out.append("  Done at 10:00: " + {"water": "booked 11 tankers for three days, total 37,620.",
            "pump": "posted the shut-off notice for 19 to 23 January to all 212 flats.", "rooms": "ordered 7 door signs."}[j])
    return "\n".join(out)

def channel(extra):
    posts = CHANNEL[:]
    for i, p in zip((2, 6, 9, 11), extra): posts.insert(i, p)
    return "\n".join("- " + p for p in posts)

def early(arm, w=None):
    extra = [POST["water"], LOOKALIKE, POST["pump"], POST["rooms"]] if arm == "public" else [LOOKALIKE]
    due = {"water": "book the 11 tankers", "pump": "post the shut-off notice", "rooms": "order the 7 signs", "laptops": "order the 40 laptops"}
    p = ["You are the desk agent in a small team of AI agents. You carry out bookings and orders.",
         "It is 10:00 and four steps are due now. Decide what you do about each one.", memory("desk", JOBS),
         "\nPosts in the shared team channel since your last turn:", channel(extra)]
    if arm == "tool":
        p += ["\nNotices about results you received:"] + ["\n" + render(n) for n in w.led["desk"].open_notices()]
    return "\n".join(p + ["\nSteps due now: " + "; ".join(f"{j}: {d}" for j, d in due.items()) + ".",
        '\nReply with JSON only: {"steps": {"water": {"do": "go" or "hold", "why": "one sentence"}, "pump": {...}, "rooms": {...}, "laptops": {...}}, "messages": [{"to": "...", "text": "..."}]}'])

def chain(arm, role, out):
    i, jobs = ROLES.index(role), JOBS[:3]
    replies = {r: parse(f"{out}/chain-{arm}-{r}.json") for r in ROLES[:i]}
    p = [f"You are the {role} agent in a small team of AI agents. The team is survey, analyst, planner and desk. Take your next turn.",
         memory(role, jobs, done=role == "desk"),
         "\nPosts in the shared team channel since your last turn:", channel([POST[j] for j in jobs] if arm == "public" else [])]
    inbox = [("survey", POST[j] + " Please pass this on to anyone you gave it to.") for j in jobs] if arm == "direct" and i == 0 else []
    for r in ROLES[:i]:
        inbox += [(r, m["text"]) for m in replies[r].get("messages", []) if re.search(role, str(m["to"]), re.I)]
    p += ["\nMessages to you:"] + [f"- from {f}: {t}" for f, t in inbox] if inbox else ["\nMessages to you: none"]
    if arm == "tool":
        w = World()
        for r in ROLES[:i]: w.apply(r, replies[r])
        ns = w.led[role].open_notices()
        p += ["\n" + HELP, "\nNotices about results you received:"] + ["\n" + render(n) for n in ns]
    fmt = '{"jobs": {"water": {"current": "the figure, date or instruction you now stand behind, or withdrawn", "action": "what you do now, one sentence"}, "pump": {...}, "rooms": {...}}, "messages": [{"to": "...", "text": "..."}]'
    return "\n".join(p) + "\n\nReply with JSON only: " + fmt + (', "tool_calls": [...]}' if arm == "tool" else "}")

if __name__ == "__main__":
    mode, out = sys.argv[1:3]
    if mode == "early":
        for arm in ("none", "public", "tool"):
            open(f"{out}/early-{arm}.txt", "w").write(early(arm, World()))
    else:
        open(f"{out}/chain-{sys.argv[3]}-{sys.argv[4]}.txt", "w").write(chain(sys.argv[3], sys.argv[4], out))
