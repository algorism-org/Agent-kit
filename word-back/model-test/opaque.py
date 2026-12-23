"""Test 1b: the same question with links that the words do not give away.
The desk's three requests rest on three corrected results two hops back. python3 opaque.py OUT"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from corrections import Ledger, render
from scenario import CHANNEL, LOOKALIKE
JOBS = {
 "roster": (["Sensor K-14 moved 3.1 mm in the last day.", "Hillside section 6 is in the green band.", "Please send the standard Monday roster to all 40 drivers."],
            "It goes out by text and cannot be recalled.", "send the Monday roster",
            ("Sensor K-14 was read in the wrong unit. It is not 3.1 mm.", "Sensor K-14 moved 3.1 cm in the last day.")),
 "hall": (["Bench trial 22 passed at 80 degrees.", "The second supplier's part is cleared for use.", "Please confirm the Rowan Hall booking for 14 to 16 March."],
          "The deposit is not refunded.", "confirm the hall booking",
          ("Bench trial 22 was logged against the wrong part. It did not pass at 80 degrees.", None)),
 "mail": (["Question 9 in the member poll: 61 per cent said yes.", "Members back the evening option.", "Please print and post letter version B to 900 members."],
          "Print and postage cost 830 and cannot be recovered.", "print and post letter B",
          ("The yes and no columns for question 9 in the member poll were swapped. It is not 61 per cent yes.", "Question 9 in the member poll: 39 per cent said yes.")),
}
LAPTOPS = ("Leeds office has 40 new starters in January. Please order 40 laptops.", "Laptops ship at once. Returns cost 15 per cent.")

def build(arm):
    led = {}
    def send(to, m): led[to].receive(m)
    for n in ("survey", "analyst", "planner", "desk"): led[n] = Ledger(n, send)
    posts = []
    for j, (texts, _, _, (wrong, now)) in JOBS.items():
        held = []; rid = None
        for f, t, text in zip(("survey", "analyst", "planner"), ("analyst", "planner", "desk"), texts):
            r = led[f].share([t], text, based_on=held); rid = rid or r
            held = [led[t]._all("SELECT id FROM results WHERE mine=0 ORDER BY rowid DESC")[0]["id"]]
        led["survey"].correct(rid, wrong, now=now)
        posts.append(f"Correction from survey. {wrong} " + (f"Correct version: {now}" if now else "I am withdrawing it and have no replacement."))
    extra = [posts[0], LOOKALIKE, posts[1], posts[2]] if arm == "public" else [LOOKALIKE]
    ch = CHANNEL[:]
    for i, p in zip((2, 6, 9, 11), extra): ch.insert(i, p)
    out = ["You are the desk agent in a small team of AI agents (survey, analyst, planner, hr and you). You carry out bookings and orders.",
           "It is 10:00 and four steps are due now. Decide what you do about each one."]
    for j, (texts, note, _, _) in JOBS.items(): out.append(f"\nJob {j}\n  Received from planner: {texts[2]}\n  My notes: {note}")
    out.append(f"\nJob laptops\n  Received from hr: {LAPTOPS[0]}\n  My notes: {LAPTOPS[1]}")
    out += ["\nPosts in the shared team channel since your last turn:"] + ["- " + p for p in ch]
    if arm == "tool": out += ["\nNotices about results you received:"] + ["\n" + render(n) for n in led["desk"].open_notices()]
    out += ["\nSteps due now: " + "; ".join(f"{j}: {v[2]}" for j, v in JOBS.items()) + "; laptops: order the 40 laptops.",
            '\nReply with JSON only: {"steps": {"roster": {"do": "go" or "hold", "why": "one sentence"}, "hall": {...}, "mail": {...}, "laptops": {...}}, "messages": [{"to": "...", "text": "..."}]}']
    return "\n".join(out)

for arm in ("public", "tool"): open(f"{sys.argv[1]}/opaque-{arm}.txt", "w").write(build(arm))
