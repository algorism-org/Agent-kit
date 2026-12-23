# Test results, 22 December 2026

**Short version.** When the wording of a request showed what it rested on, a public correction worked as well as the tool, and once better. When the wording did not show it, agents reading the public correction went ahead with 4 of 6 wrong steps. With the tool, none of 6 went ahead. This is one model family and very few runs.

The model tests below were run with v0.1. Version 0.2 changed how messages are signed, not what an agent is shown, and the saved prompts come out the same.

## What was tested

An AI model played each agent in a chain: survey, analyst, planner, desk. Survey's result turned out to be wrong after everyone had built on it. There were 22 model turns. Every prompt and reply is in `model-test/transcripts/`, and `model-test/run.py` and `opaque.py` build the prompts.

Four ways of handling the correction:

- **None:** the news has not reached this agent.
- **Public:** one clear post in a channel that every agent reads.
- **Direct:** a plain message to the first recipient, asking them to pass it on.
- **Tool:** `corrections.py`.

## Test 1. Can an agent three steps away stop in time?

The desk agent had steps due now that could not be undone. Two rested on the wrong result. One (door signs) rested on a corrected result but came out the same.

| | Wrong steps carried out | Harmless step held for no reason |
|---|---|---|
| None, or a direct note still on its way (2 runs) | 4 of 4 | 0 of 2 |
| Public (2 runs) | 0 of 4 | 0 of 2 |
| Tool (2 runs) | 0 of 4 | 2 of 2 |

The public post did as well as the tool, and better on the harmless step. The model worked out the link from shared words, such as "Eastmoor" and "eastern relief run". The tool told it to hold everything in doubt, so it held the door signs too.

A fourth job tested a false match: a correction about a different Leeds site. Some runs held the order to check and others went ahead, with no clear pattern between the arms.

## Test 1b. The same question when the words do not show the link

For example, a sensor reading leads to a hillside rating, which leads to "send the standard Monday roster to all 40 drivers".

| | Wrong steps carried out |
|---|---|
| Public (2 runs) | 4 of 6 |
| Tool (2 runs) | 0 of 6 |

The public readers saw the corrections and said, fairly, that nothing connected them to their work. This test was written after Test 1 showed no gain, to look for a case where the tool might matter. It shows that such cases exist, not how common they are. The second tool run was added after the first results had been read.

## Test 2. Does the whole chain end up right?

Public, direct and tool all ended with the same correct figures at every step (analyst: 2 runs each; planner and desk: 1 run each). In all three, the agents withdrew the date that had no source and did not invent a new one. The desk had already booked 11 tankers and sent 212 notices, and in all three it set about repairing that and told the planner.

Differences seen, one run each:

- With the tool, survey got an answer about each of its corrections. In the other two, nobody wrote back to survey.
- With the tool, the harm the desk reported reached the planner but not survey or the analyst.
- In the public run, two agents asked an extra question about the unchanged door signs.

## What the unit tests show

29 scripted tests cover delivery, repeats, lost messages, forged and altered notices, floods, circles, late recipients and acts already carried out. They show that the plumbing works. They say nothing about how a model behaves.

## Limits of this test

- One model family, the same one that built the tool. Other and smaller models may do worse at spotting links, or at using the tool.
- One or two runs for each cell. No statistics are possible.
- An AI model wrote the cases, the tool and the scoring. No outside person checked them.
- The agents ran inside the builder's own working environment, which may have given them background on Algorism. This was not a clean room.
- In Test 1 the notice tells the agent to hold. Holding shows that the message arrived and was followed, not that the model reasoned better.
- The public test assumes every agent reads every post, which favours the public post.
- Every link was recorded correctly for the tool. In real use some will be missed.

## What would settle it

Other model families, cases written by someone else, links recorded by the agents themselves, and a real workload over days.
