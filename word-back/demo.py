"""python3 demo.py     Three agents, one wrong count, one correction. No model and no network needed."""
from corrections import Ledger, render

agents = {}
def send(to, message):                       # your queue, HTTP call or A2A message goes here
    agents[to].receive(message)
for name in ("survey", "planner", "desk"):
    agents[name] = Ledger(name, send)        # add path="survey.db" to keep records between runs
survey, planner, desk = agents.values()
def newest(agent): return agent.held()[-1]["id"]

print("1. A result is passed on, and the next agent builds on it.")
count = survey.share("planner", "5,010 households need water")
order = planner.share("desk", "Book 11 tankers", based_on=[newest(planner)])

print("2. Survey finds its mistake and corrects it once.\n")
survey.correct(count, was_wrong="One village was misread as 2,940.", now="4,010 households need water")

print("What the desk agent sees, two steps away, before the planner has done anything:\n")
print(render(desk.open_notices()[0]))
print("\nWhat the planner sees:\n")
print(render(planner.open_notices()[0]))

print("\n3. The planner redoes its own work, then tells survey.")
planner.correct(order, was_wrong="11 was worked out from the wrong count.", now="Book 9 tankers")
planner.answer(newest(planner), "redone")

print("4. The desk had already booked. The tool cannot undo that, so it stays open.")
desk.answer(newest(desk), "too_late", "11 booked at 10:00, no refund.")
print("   Planner's open list:", planner.outstanding(order))

print("5. The desk repairs what it can and says so.")
desk.answer(newest(desk), "redone", "Two tankers released to the next village.")
print("   Planner's open list:", planner.outstanding(order))
print("   Survey's open list: ", survey.outstanding(count))
