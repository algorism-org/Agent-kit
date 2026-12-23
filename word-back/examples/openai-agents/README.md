# Word Back with the OpenAI Agents SDK

Three agents run separately: survey, planner and desk. Survey's count turns out to be wrong after the planner has built an order on it. The desk is about to book 11 tankers, which cannot be undone.

| | Tankers (rest on the wrong count) | Laptops (do not) |
|---|---|---|
| Without Word Back | 11 booked | 40 ordered |
| With Word Back | held, then 9 booked once the planner has redone its work | 40 ordered |

The desk is stopped before the planner has run again.

## The part to copy

Put `corrections.py` and `word_back_agents.py` in your project, and run `pip install cryptography`. There are three places where they meet the SDK:

```python
# 1. Before every model call, open notices go in front of the agent.
config = RunConfig(call_model_input_filter=show_notices(ledger))

# 2. A step that cannot be undone is refused while the result it rests on has an open notice.
@function_tool(tool_input_guardrails=[hold_if_open(ledger)])
async def book_tankers(count: int, rests_on: str) -> str: ...

# 3. After a run, its result is shared with a note of what it rests on.
result = await Runner.run(planner, task, run_config=config)
ledger.share("desk", result.final_output, based_on=[count_id])
```

Add `settling_tools(ledger)` to the agent's tools so that it can correct its own work and answer the sender. Call `ledger.receive(message)` whenever a message arrives.

## Run it

```
pip install -r requirements.txt
python3 example.py
python3 -m unittest -v
```

No API key is needed and nothing is paid for. The models are scripted stand-ins from the SDK's own `agents.testing` module.

## When you do not need this

If your agents hand off to each other inside one run, the SDK already passes the conversation on by default. A correction made before the handoff is there for the next agent to read, and one of the tests shows this. Word Back is for the other cases: agents that run separately, belong to different owners, or finished before the mistake was found.

## What the tests do and do not show

Eight tests cover a correction that arrives in the middle of a run, one that arrives too late, an unaffected step that still goes ahead, a streamed run, and the same story without Word Back.

They show that the wiring works. The models follow a script, so the tests say nothing about how a real model would behave. A real model may leave a notice unanswered, or answer it badly.

## Limits

- Step 2 is a check in code, so it holds even if the model ignores the notice. It depends on `rests_on`: if the model gives the id of a different result that it holds, the check looks at the wrong one.
- Once the agent has answered a notice, the check no longer stops it. It could still book the old number.
- Use `async` tools for anything that touches a Ledger. The SDK runs ordinary functions in another thread, and a Ledger must stay in one.
- Nothing wakes an agent up when a notice arrives. Your own code decides when to run it again.
- By default the SDK records traces and sends them to OpenAI when an API key is set. Notices would be part of them. The example turns tracing off.

Tested with openai-agents 0.29.0 on Python 3.13, 22 December 2026. This example is not made or endorsed by OpenAI. MIT licence, like the rest of the `word-back` folder.
