"""python3 -m unittest -v    Needs openai-agents. The models are scripted: no API key, no cost.
These tests show that the wiring works. They do not show how a real model would behave."""
import unittest
from example import Office, call, say
from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, function_call
from word_back_agents import show_notices


class Example(unittest.IsolatedAsyncioTestCase):
    async def office(self, word_back=True):
        o = Office(word_back)
        self.addCleanup(lambda: [l.close() for l in o.ledgers.values()])
        await o.pass_on()
        return o

    async def test_without_word_back_the_wrong_booking_goes_out(self):
        o = await self.office(word_back=False)
        o.during_price_check = o.survey_finds_its_mistake
        await o.run("desk", *o.desk_script())
        self.assertEqual((o.booked, o.ordered), ([11], [40]))

    async def test_correction_in_mid_run_stops_only_the_step_it_affects(self):
        o = await self.office()
        o.during_price_check = o.survey_finds_its_mistake
        _, model = await o.run("desk", *o.desk_script())          # the planner has not run again
        self.assertEqual((o.booked, o.ordered), ([], [40]))
        seen = [str(c.input) for c in model.calls]
        self.assertNotIn("in doubt", seen[0])
        self.assertIn("in doubt", seen[1])                         # shown at the very next model call
        self.assertIn("Not done.", seen[2])
        self.assertNotIn("in doubt", str([c.system_instructions for c in model.calls]))

    async def test_after_the_planner_redoes_its_work_the_right_booking_goes_out(self):
        o = await self.office()
        o.survey_finds_its_mistake()
        await o.planner_redoes_its_work()
        await o.run("desk",
            call("book_tankers", count=9, rests_on=o.order_at_desk),   # not answered yet: held
            call("answer_sender", received_id=o.order_at_desk, outcome="redone", note="Using 9."),
            call("book_tankers", count=9, rests_on=o.order_at_desk), say("Done."))
        self.assertEqual(o.booked, [9])
        _, model = await o.run("desk", say("Done."))              # a later run still sees the change
        self.assertIn("Book 11 tankers (corrected: Book 9 tankers)", str(model.first_call.input))
        self.assertEqual(o.ledgers["survey"].outstanding(o.count), {})
        self.assertEqual(o.ledgers["planner"].outstanding(o.order), {})

    async def test_too_late_stays_open_until_repaired(self):
        o = await self.office()
        await o.run("desk", *o.desk_script())
        self.assertEqual(o.booked, [11])                           # the run is over
        o.survey_finds_its_mistake()
        await o.planner_redoes_its_work()
        await o.run("desk", call("answer_sender", received_id=o.order_at_desk, outcome="too_late",
                                 note="11 booked, no refund."), say("Done."))
        self.assertIn("needs repair", o.ledgers["planner"].outstanding(o.order)["desk"])
        await o.run("desk", call("answer_sender", received_id=o.order_at_desk, outcome="redone",
                                 note="Two tankers released."), say("Done."))
        self.assertEqual(o.ledgers["planner"].outstanding(o.order), {})

    async def test_planner_cannot_answer_before_settling_its_own_order(self):
        o = await self.office()
        o.survey_finds_its_mistake()
        _, model = await o.run("planner", call("answer_sender", received_id=o.count_at_planner,
                                               outcome="redone", note=""), say("Done."))
        self.assertIn("call correct() or stands()", str(model.last_call.input))
        self.assertIn("planner", o.ledgers["survey"].outstanding(o.count))

    async def test_a_made_up_or_missing_id_is_refused(self):
        o = await self.office()
        await o.run("desk", call("book_tankers", count=11, rests_on="made-up"),
                    call("book_tankers", count=11), say("Done."))
        self.assertEqual(o.booked, [])

    async def test_streamed_runs_are_covered_too(self):
        o = await self.office()
        o.survey_finds_its_mistake()
        model = ScriptedModel(o.desk_script())
        run = Runner.run_streamed(o.agent("desk", model), "Go on.", run_config=RunConfig(
            tracing_disabled=True, call_model_input_filter=show_notices(o.ledgers["desk"])))
        async for _ in run.stream_events(): pass
        self.assertIn("in doubt", str(model.first_call.input))
        self.assertEqual((o.booked, o.ordered), ([], [40]))

    async def test_a_handoff_in_one_run_already_passes_the_history_on(self):
        """No Word Back here. If the correction is made before the handoff, the next agent sees it."""
        desk_model = ScriptedModel([say("Done.")])
        desk = Agent(name="desk", model=desk_model)
        survey = Agent(name="survey", handoffs=[desk], model=ScriptedModel(
            [[*say("Correction: 4,010 households, not 5,010."),
              function_call("transfer_to_desk", {}, call_id="h1")]]))
        await Runner.run(survey, "Count the households.", run_config=RunConfig(tracing_disabled=True))
        self.assertIn("4,010 households, not 5,010", str(desk_model.last_call.input))


if __name__ == "__main__":
    unittest.main()
