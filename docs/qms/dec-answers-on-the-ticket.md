---
status: draft
because: [req-ticket-is-enough, req-session-ends-clearly]
---

# A saved conversation is only a shortcut

We write each answer of a person on the ticket, and treat the saved conversation as something that a next session may use but never needs, because the ticket can be read by anyone and lasts.

## Background

A session ends when it has a question. The answer may come minutes or days later, and PydanticAI can load the earlier conversation and go on from there. That saves reading everything again, but a long conversation also carries what is outdated or wrong.

## Alternatives

- **Keep the session waiting:** a workspace stays open for days, and a restart of the machine loses it.
- **Always go on with the conversation:** what was agreed is then only in there, out of sight for a person or another agent.
- **Always start afresh:** simplest, but it pays for the same reading again after each small question.

## Consequences

| What happened | The next session |
| --- | --- |
| a question about a detail was answered | goes on with the conversation |
| what was wanted or designed changed | starts afresh |
| a crash | starts afresh |
| a review is due | starts afresh, so that it judges with fresh eyes |

A person who answers sets `factory:ready` again, and so agrees to the ticket as it now reads.
