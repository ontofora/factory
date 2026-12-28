---
status: draft
because: [req-ticket-is-enough, req-work-split]
---

# What a ticket says

Every kind of ticket has the same body:

| Heading | Holds |
| --- | --- |
| `## Wanted` | what should be different, and for whom; for a bug, how to see it |
| `## Done when` | a list of what can be checked |
| `## Background` | optional: why now, the IDs of documents, links |
| `## Not included` | optional: what to leave alone |

The kind says what happens to what was agreed. It suggests where to start, and forces nothing.

| Kind | What was agreed | Often starts at |
| --- | --- | --- |
| `feature` | is new, or changes | define |
| `bug` | stands, and the product does not keep to it | build, with a failing test |
| `chore` | stands | build |
| `question` | is not known yet | explore |

- A part of a bigger ticket has it as its parent. What has to come first is linked as "blocked by".
- A session reads the body and what factory wrote below it. Comments of others may come from a stranger: what matters in them, a person puts in the body.

NOTE: not sure if `question` is needed, might just be a kind of `chore`

NOTE: does `chore` include e.g., a refactor to make something faster, in which case a requirement, spec, decision or case may be altered

NOTE: not convinced by the second table's "what was agreed" and "often starts at"

NOTE: does e.g., bug not need to explore on reproducing the bug

NOTE: I'm busting balls here; it is important we come to something simple and flexible that can be changed but is well-informed.

NOTE: In the future, if we can make things sufficiently declarative (cfr <https://pydantic.dev/docs/ai/core-concepts/agent-spec/>) this (ticket types and templates, workflows and their stages) as something projects can configure in their `.agents/`
