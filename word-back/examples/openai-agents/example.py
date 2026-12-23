"""Three agents that run separately: survey, planner and desk.   python3 example.py

Survey's count is wrong. The planner built an order on it. The desk is about to book.
The models are scripted stand-ins from the SDK, so this needs no API key and costs nothing.
To use a real model, pass a model name to `agent()` in place of the script.
"""
import asyncio, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

from agents import Agent, RunConfig, Runner, function_tool
from agents.testing import ScriptedModel, assistant_message, function_call
from corrections import Ledger
from word_back_agents import hold_if_open, settling_tools, show_notices


class Office:
    """One Ledger for each agent, and the desk's tools. With word_back=False the notices
    and the check are left out, and everything else is the same."""

    def __init__(self, word_back=True):
        self.word_back, self.booked, self.ordered, self.during_price_check = word_back, [], [], None
        self.ledgers = {n: Ledger(n, self.send) for n in ("survey", "planner", "desk", "hr")}
        guard = [hold_if_open(self.ledgers["desk"])] if word_back else []

        @function_tool
        async def check_price(item: str) -> str:
            """Look up a price."""
            if self.during_price_check:
                self.during_price_check()        # a correction arrives in the middle of the run
            return "1,140 a day each"

        @function_tool(tool_input_guardrails=guard)
        async def book_tankers(count: int, rests_on: str) -> str:
            """Book tankers. This cannot be undone. rests_on: id of the result you act on."""
            self.booked.append(count)
            return f"Booked {count}."

        @function_tool(tool_input_guardrails=guard)
        async def order_laptops(count: int, rests_on: str) -> str:
            """Order laptops. This cannot be undone. rests_on: id of the result you act on."""
            self.ordered.append(count)
            return f"Ordered {count}."

        self.tools = {"desk": [check_price, book_tankers, order_laptops]}

    def send(self, to, message):                 # your queue, HTTP call or A2A message goes here
        self.ledgers[to].receive(message)

    def agent(self, name, model):
        extra = settling_tools(self.ledgers[name]) if self.word_back else []
        return Agent(name=name, model=model, tools=self.tools.get(name, []) + extra,
                     instructions=f"You are the {name} agent. Settle open notices before you act.")

    async def run(self, name, *steps):
        """One separate run for one agent. Returns the result and the scripted model."""
        ledger, model = self.ledgers[name], ScriptedModel(steps)
        task = "Results you hold:\n" + "\n".join(map(as_line, ledger.held()))
        config = RunConfig(tracing_disabled=True,
                           call_model_input_filter=show_notices(ledger) if self.word_back else None)
        result = await Runner.run(self.agent(name, model), task, run_config=config)
        model.assert_complete()
        return result, model

    async def pass_on(self):
        """Survey and planner each finish a run, and share the result with what it rests on."""
        survey, planner, desk, hr = (self.ledgers[n] for n in ("survey", "planner", "desk", "hr"))
        count, _ = await self.run("survey", say("5,010 households need water"))
        self.count = survey.share("planner", count.final_output, based_on=[])
        self.count_at_planner = planner.held()[-1]["id"]
        order, _ = await self.run("planner", say("Book 11 tankers"))
        self.order = planner.share("desk", order.final_output, based_on=[self.count_at_planner])
        self.order_at_desk = desk.held()[-1]["id"]
        hr.share("desk", "Order 40 laptops", based_on=[])
        self.laptops_at_desk = desk.held()[-1]["id"]

    def survey_finds_its_mistake(self):
        self.ledgers["survey"].correct(self.count, "One village was misread as 2,940.",
                                       now="4,010 households need water")

    def desk_script(self):
        """The same moves with or without Word Back: check a price, book 11, order 40, finish."""
        return (call("check_price", item="tanker"),
                call("book_tankers", count=11, rests_on=self.order_at_desk),
                call("order_laptops", count=40, rests_on=self.laptops_at_desk), say("Done."))

    async def planner_redoes_its_work(self):
        await self.run("planner",
            call("correct_my_result", result_id=self.order, now="Book 9 tankers",
                 was_wrong="11 was worked out from the wrong count."),
            call("answer_sender", received_id=self.count_at_planner, outcome="redone", note="Now 9."),
            say("Done."))


def as_line(r):
    """A result as the agent should read it now, with its correction beside it if there is one."""
    c = r["correction"]
    return f"- {r['id']}: {r['body']}" + (f" (corrected: {c['now'] or 'withdrawn'})" if c else "")

_ids = iter(range(10**9))
def call(tool, **arguments): return [function_call(tool, arguments, call_id=f"call_{next(_ids)}")]
def say(text): return [assistant_message(text)]


async def main():
    for word_back in (False, True):
        o = Office(word_back)
        await o.pass_on()
        o.during_price_check = o.survey_finds_its_mistake
        await o.run("desk", *o.desk_script())
        print(f"{'With' if word_back else 'Without'} Word Back: tankers booked {o.booked}, laptops ordered {o.ordered}")
    print("\nThe planner has not run again yet. The desk was warned anyway, and only the tankers were held.")
    o.during_price_check = None
    await o.planner_redoes_its_work()
    await o.run("desk", call("answer_sender", received_id=o.order_at_desk, outcome="redone", note="Using 9."),
                call("book_tankers", count=9, rests_on=o.order_at_desk), say("Done."))
    print(f"After the planner redid its work: tankers booked {o.booked}")
    print("Still open for the planner:", o.ledgers["planner"].outstanding(o.order) or "nothing")

if __name__ == "__main__":
    asyncio.run(main())
