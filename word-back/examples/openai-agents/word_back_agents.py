"""Connects Word Back to the OpenAI Agents SDK. Copy this file next to corrections.py.

    ledger.share(...)          after a run, to pass its result on and say what it rests on
    show_notices(ledger)       puts open notices in front of the model before every model call
    hold_if_open(ledger)       refuses a tool call that rests on a result with an open notice
    settling_tools(ledger)     lets the agent correct its own work and answer the sender

Tested with openai-agents 0.29.0. Not made or endorsed by OpenAI. MIT licence.
"""
import json
from typing import Literal

from agents import ToolGuardrailFunctionOutput, function_tool, tool_input_guardrail
from corrections import Unsettled, render


def show_notices(ledger):
    """For RunConfig(call_model_input_filter=...). Runs before each model call, so a notice
    that arrives in the middle of a run is seen at the next step. The notice goes in as an
    ordinary message, not as instructions, because its words come from another agent."""
    def add(data):
        notices = ledger.open_notices()
        if notices:
            text = "\n\n".join(render(n) for n in notices)
            data.model_data.input.append({"role": "user", "content": text})
        return data.model_data
    return add


def hold_if_open(ledger):
    """For function_tool(tool_input_guardrails=[...]) on any step that cannot be undone.
    The tool needs a `rests_on` argument: the id of the received result it acts on.
    This is a check in code, so it holds even if the model ignores the notice."""
    @tool_input_guardrail
    def check(data):
        try:
            rests_on = json.loads(data.context.tool_arguments)["rests_on"]
        except (ValueError, KeyError, TypeError):
            rests_on = None
        if rests_on not in [r["id"] for r in ledger.held()]:
            return ToolGuardrailFunctionOutput.reject_content(
                "Not done. rests_on must be the id of a result you hold.")
        if rests_on in [n["id"] for n in ledger.open_notices()]:
            return ToolGuardrailFunctionOutput.reject_content(
                "Not done. There is an open notice about the result this rests on.")
        return ToolGuardrailFunctionOutput.allow()
    return check


def settling_tools(ledger):
    """Tools an agent uses to settle a notice. They are async on purpose: the SDK runs
    ordinary functions in another thread, and a Ledger must stay in one thread. Errors are
    returned as text, because by default the SDK hides their wording from the model."""
    def attempt(step, *args, **kwargs):
        try:
            step(*args, **kwargs)
            return "Done."
        except (Unsettled, ValueError, KeyError) as error:
            return f"Not done. {error}"

    @function_tool
    async def correct_my_result(result_id: str, was_wrong: str, now: str | None) -> str:
        """Correct a result you passed on. Everyone you sent it to is told. now=null withdraws it."""
        return attempt(ledger.correct, result_id, was_wrong, now=now)

    @function_tool
    async def my_result_stands(result_id: str) -> str:
        """You rechecked a result you passed on and it still holds."""
        return attempt(ledger.stands, result_id)

    @function_tool
    async def answer_sender(received_id: str, note: str,
                            outcome: Literal["redone", "unaffected", "too_late", "declined"]) -> str:
        """Tell the sender what you did about a correction. Settle your own work first."""
        return attempt(ledger.answer, received_id, outcome, note)

    return [correct_my_result, my_result_stands, answer_sender]
