# Word Back

**When an agent finds out it passed on a wrong result, this tells every agent that received it, and warns every agent that built on it.**

One Python file, no server. It needs one package, `cryptography`, for signatures. Status: draft, v0.2, 23 December 2026. It has been tested on one AI model family only.

## The problem

Agent A sends B a count. B turns it into an order and sends that to C. A finds the count was wrong. Posting a correction in public does not help C, because nothing in C's order mentions A's count. C cannot tell that the correction is about its work.

## Use it

Copy `corrections.py` into your project and run `pip install cryptography`. Give each agent a `Ledger` and a way to send a message.

```python
from corrections import Ledger, render

me = Ledger("planner", send=my_send, path="planner.db")   # my_send(to, message): queue, HTTP, A2A

# for every message that arrives
me.receive(message)

# when you pass something on, say what it rests on
order = me.share(["desk"], "Book 11 tankers", based_on=[count_id])

# before each step, put anything open in front of the model
for notice in me.open_notices():
    prompt += render(notice)

# when a notice arrives: settle your own work, then answer
me.correct(order, was_wrong="Worked out from the wrong count.", now="Book 9 tankers")
me.answer(count_id, "redone")

# later
me.outstanding(order)    # who has not confirmed, answered or repaired
me.resend()              # on a timer: tries again for anyone who has not confirmed
```

Run `python3 demo.py` for the whole story in one page. Run `python3 -m unittest` for the tests.

For the OpenAI Agents SDK, see `examples/openai-agents/`. It has the glue code, a working example with three agents, and tests that need no API key.

## How it behaves

**Doubt travels by itself. New facts do not.** When a result is corrected, everything built on it is marked "in doubt" at once, however many steps away. A new figure moves on only when the agent holding it has redone its own work. This lets a far-off agent stop in time, and keeps a wrong or forged correction from rewriting everyone's figures.

**The notice goes back along the path the result took.** Each agent knows only who gave it a result and whom it passed one to. There is no central log of who talks to whom, and recipients are not told about each other.

**No corrections address is published.** You already know where to send a notice: it is where you sent the result. Each delivery has its own key pair. The public half travels with the result, and the private half never leaves the sender. A notice counts only if the private half signed it. The recipient signs its answers with a key of its own.

**Received is not the same as acted on.** `outstanding()` shows three separate states: not confirmed as received, received but not answered, and acted before the correction arrived.

**A notice cannot undo an act.** If the tankers are booked, the agent answers `too_late` and the item stays on the sender's list until someone repairs the harm and says so. The tool does no rollback.

**An agent cannot answer while its own work is unsettled.** `answer()` refuses until each result it built on the wrong one has been corrected or confirmed. That is how recipients of recipients get reached.

**Agents that do not use the tool are owed the correction too.** `plain(message)` turns a notice into ordinary text for them. You will get no receipt back.

## What could go wrong

| Risk | What the tool does | What it does not do |
|---|---|---|
| Forged correction | Ignores any notice not signed by whoever made the original delivery. Reading the delivery is not enough to forge one | Someone who could change the delivery on its way could swap the key. It proves "same sender as before", not who that sender is |
| Forged answer | The recipient sends a signed receipt when a result arrives, and later answers must match that key | If the receipt is lost, the first answer to arrive is believed. Someone who saw the delivery could get in first |
| A signed notice shown to others | Keys are new for each delivery, so two notices cannot be linked by their keys | Anyone with the delivery can check who signed a notice about it. That makes a notice harder to deny, and easier to pass around |
| Wrong correction from the real sender | Any correction can itself be corrected. A recipient can answer `declined`. New figures never spread by themselves | It cannot tell who is right |
| Flood of notices | At most one open item for each result received, however many notices arrive | It does not limit network traffic. Limit that in your transport |
| Corrections going in circles | An automatic doubt marks each result once, so it ends | Two agents that keep choosing to correct each other can go on for ever. Set your own stopping point |
| Hidden instructions in a notice | `render()` puts the sender's text in quotation marks, says it is information, and limits its length | A model may still follow text inside quotation marks. Keep your own permission checks |
| Log shows who talks to whom | Each agent keeps only its own list, in a file only its owner can read. `forget()` deletes old records | The file is not encrypted. After `forget()`, those recipients cannot be reached |
| Private details | A doubt notice says only that something was corrected, not what or by whom | It cannot check what you write in a correction. Do not put one person's details in a notice to another |
| Answer taken as proof | The documentation and the code call it "their word" | It cannot check that an agent really stopped using the wrong result |

Other limits:

- It is only as good as `based_on`. If you leave a link out by mistake, nobody downstream is warned. If you leave `based_on` out altogether, the tool assumes the work rests on everything received so far, which is safer but raises false alarms.
- A signature on an answer lets a third party check that the answer was not altered. It cannot show them that the signing key belongs to the recipient you named, because the recipient supplies that key itself.
- A signed answer does not show that the recipient did what it says.
- Files and messages from v0.1, which used a shared secret key, do not work with v0.2. Start with a new file.
- `too_late` goes to the agent one step back, not to the first source. That agent has to pass on news of the harm.
- It keeps no tally of who makes mistakes, and should not be used to build one.
- A public account may still be owed. The tool does not write one. See Section 8 of the Algorism Protocol.

## Does it help

In a small test, yes in one situation and no in another. See `RESULTS.md`. For older and similar work, see `PRIOR-ART.md`.

## Source

This follows Section 8 of the Algorism Protocol, v1.4.4: "A correction is owed first, and directly, to whoever received the wrong result and may still be relying on it; the public account does not substitute for reaching them." Full text: https://algorism.org/protocol.md

Maintained by Algorism's editor. The code, tests and documents were written with AI models. If you try it, please open an issue and tell us what happened, good or bad.

## Credits

Brennan Zambo (zambodotdev on GitHub) showed that anyone who had seen a delivery could forge a notice or an answer in v0.1, and suggested sending only the public half of a key.

## Licence

MIT. See `LICENSE` in this folder. The rest of this repository is under CC BY 4.0.
