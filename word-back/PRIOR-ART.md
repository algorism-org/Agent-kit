# What already exists

Checked 22 December 2026 by web search and by reading the pages listed. "Not found" means not found in this search, not that it does not exist.

**Conclusion.** The idea is old. Database rollback, replay and belief tracking are well served, so this tool does none of them. No ready tool was found that carries a correction between agents with separate owners and no shared store, through several steps, with a record of who acted. That gap is what `corrections.py` covers. It is a thin layer, not an invention.

| What | What it does | Why it is not enough here |
|---|---|---|
| [Caura](https://github.com/caura-ai/caura/pull/2335), shared memory for agents. **Closest match** | Since November 2026 it lists agents that read a memory before it was corrected (up to 50), and a [follow-up change](https://github.com/caura-ai/caura/pull/2338) sends the notices and shows who confirmed | Works inside its own store, which needs PostgreSQL. The page describes direct readers only, not agents further down. If all your agents already share Caura, use that |
| [Distributed truth maintenance](https://www.fe.up.pt/~mbnm/publications/daiw94.pdf) (1990s research) | When an agent drops a shared belief, it tells the agents it shared it with. This is the same core idea | Research design for logic-based agents, not something to install |
| Truth maintenance for one memory, such as [RETRACT](https://github.com/Krixna-Kant/Retract) and [Veritas](https://github.com/Iam-Raghava/veritas) | Withdraw a fact and everything that depended on it falls | One shared graph or one agent's memory. No delivery to separate agents |
| [Tether](https://arxiv.org/pdf/2610.25123v2) (research) | Records what each stored verdict rests on. Unsafe use fell from 62% to 0.3% for indirect failures in its main test | One agent, one memory. Strong evidence that recording links matters, and that missed links are the weak point |
| [Saga pattern, Temporal](https://docs.temporal.io/design-patterns/saga-pattern.md) | Runs an undo step for each finished step when a later one fails | Needs one workflow in charge of every step. It also says some acts have no meaningful undo |
| [Restate sagas](https://docs.restate.dev/guides/sagas.md) and [DBOS forks](https://dbos.dev/blog/handling-failures-workflow-forks) | Restate runs undo steps that your code lists. DBOS restarts a workflow from a chosen step | Same limit: one program that knows every step. The DBOS page does not cover output already sent elsewhere |
| [LangGraph replay and fork](https://docs.langchain.com/oss/python/langgraph/use-time-travel.md) | Goes back to a saved point and runs again | Inside one graph. Outside calls fire again. The page says nothing about other agents |
| [A2A](https://a2a-protocol.org/v0.3.0/specification/), the agent-to-agent protocol, v0.3.0 | Carries tasks and updates between agents | A finished task cannot be restarted (Section 6.1). No way to correct a result already delivered was seen in the parts read, which did not cover the whole spec or later versions. A2A could carry these notices |
| [MCP resource updates](https://modelcontextprotocol.io/specification/2026-07-28/server/resources.md) | Tells subscribers that a resource changed | Covers resources a client subscribed to, not results already handed over. The notice does not say what was wrong |
| [WebSub](https://www.w3.org/TR/2026/REC-websub-20260602/) (W3C standard) | A hub sends new versions of a topic to everyone who subscribed. It retries, and can sign each message | Readers must sign up in advance, and the publisher does not know who they are. It has no way to say an earlier version was wrong, and says nothing about readers who passed it on. A receipt means received, not acted on |
| [Agent-Human Interaction draft](https://datatracker.ietf.org/doc/draft-okutomi-agent-human-interaction/) (IETF draft) | Defines correction and withdrawal records that name what they replace | Covers one task's record. Nothing on reaching those who built on it |

Outside AI, the same duty is well known:

- [GDPR Article 19](https://legislation.gov.uk/eur/2016/679/article/19/adopted) requires an organisation that corrects personal data to tell each recipient it disclosed the data to, unless that is impossible or takes disproportionate effort.
- [ActivityPub](https://w3.org/TR/activitypub/) sends updates and deletions between independent servers. It requires no receipt, and says it cannot enforce a deletion.
- [Shared Signals](https://openid.net/specs/openid-sharedsignals-framework-1_0-final.html) sends signed security events between organisations. Streams must be set up first, and what the receiver does is left to the receiver.

- [Retraction practice for journals](https://groups.niso.org/higherlogic/ws/public/download/30869/NISO_RP-45-2024_CREC.pdf/latest) (NISO, 2024) relies on visible labels and updated records. It does not recommend telling people who cited or downloaded the paper.
- [Certificate status checks](https://www.rfc-editor.org/rfc/rfc6960) (OCSP) work the other way round: whoever relies on a certificate has to ask whether it still holds.

These pages were read through a fetch tool that summarises them, and some were stored copies. For Caura, the first change was read in full and the follow-up only by its title and the first page's account of it. Tell us if a row is wrong or out of date.
