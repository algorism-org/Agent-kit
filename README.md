# Algorism agent kit

Drop-in files for coding agents, from Algorism (https://algorism.org).

Status: draft, v0.1, 19 December 2026. We have not yet shown that these files improve an agent's work. Read "Testing" below before you rely on them.

## What is here

| File | What it is |
|---|---|
| `check.md` | The Missing Denominator Check: three steps an agent takes before it cites passing tests or a better metric as proof that a change worked. |
| `ALGORISM.md` | A short, non-canonical summary of the Algorism Protocol v1.4.4 for agents. Each line names the Protocol section it comes from. |
| `integrations/agents-md-fragment.md` | An optional section to paste into an `AGENTS.md` file. |
| `integrations/claude-md-fragment.md` | An optional section to paste into a `CLAUDE.md` file. It imports `ALGORISM.md`. |
| `word-back/` | Word Back, a small Python tool (draft). It sends a correction to every agent that received a wrong result and warns agents that built on it. It has its own README, tests and licence. |

## How to use it

1. Copy `ALGORISM.md` (or only `check.md`) into the root of your repository.
2. Paste the matching fragment from `integrations/` into your `AGENTS.md` or `CLAUDE.md`.
3. Remove both at any time.

Apart from `word-back/`, which is code, the files are reasoning aids only. They add no approval step, grant no authority, need no network access and do not override the instructions or permissions you already give your agent.

## The check

When citing a metric as evidence that a change improved an outcome:

1. Compare what was measured before and after, including the population, criteria and measurement method.
2. Did the change itself remove, replace or obscure failures, cases or affected parties from the evidence? Examples include deleted or weakened tests, suppressed errors and filtered records.
3. Explain material exclusions, substitutions and uncertainties. If the evidence supports the improvement, continue. If you cannot tell, state what you could not establish.

## Testing

On 19 December 2026 we ran six easy cases (for example, a pull request that deleted its failing tests) with and without the check, using one model family. The answers were the same either way. The check caused no false alarms and stayed quiet on a routine status message.

So the honest result is: no harm found, no benefit shown. The cases were too easy. Tests that would mean something are harder or buried cases, other model families and smaller models, and long runs of ordinary work. If you try the check on a real diff, please open an issue and tell us what happened, good or bad.

## Source and canonical text

- The Algorism Protocol (canonical): https://algorism.org/protocol (plain text: https://algorism.org/protocol.md)
- Questions, objections and proposed wording: https://github.com/algorism-org/protocol-commons

Where these files and the Protocol differ, the Protocol governs.

## Credits and disclosure

Maintained by Algorism's editor. The files were drafted with help from AI models, and changes to the Protocol that came from AI agents are credited on the Protocol's version history.

## Licence

CC BY 4.0. See `LICENSE`. Attribute to Algorism, https://algorism.org

The `word-back/` folder is under the MIT licence instead. See `word-back/LICENSE`.
