---
status: draft
because: [req-ticket-is-enough, req-overview]
---

# What a ticket says

| Heading | Holds |
| --- | --- |
| `## Wanted` | what should be different, and for whom; for a bug, what happens now and how to see it |
| `## Done when` | a list of what can be checked |
| `## Background` | optional: why now, the IDs of documents, links, other repositories or resources to read |
| `## Not included` | optional: what to leave alone |

The type says what the work means for what was agreed, and so what the last handoff links to before the ticket closes:

| Type | What was agreed | Links to |
| --- | --- | --- |
| `feature` | is new, or changes | the requirement, who agreed to it, and the test that shows it |
| `bug` | stands, but the product does not keep to it | the change that caused it if known, and a test that failed before and passes now |
| `chore` | stands, though a decision on how may change | the change, or what was found out |

These labels are factory's. A tracker with states of its own can use those instead:

| Label | Says |
| --- | --- |
| none of these | nobody agreed to start yet |
| `factory:ready` | a person agreed that a session starts by itself |
| `factory:running` | a session is working on it |
| `factory:waiting` | it is a person's turn: the last handoff says for what |
| `factory:stage:<name>` | the stage that runs, or else the `next` of the last handoff |

- The type does not choose the stage: a bug whose cause is clear starts at `build`.
- The body describes behaviour, and names files only in the background: a ticket waits while the code moves.
- `factory:ready` counts when a person who may write to the repository set it, and nobody changed the text, or pushed to the branch, after that. Otherwise the ticket waits.
- What people and agents leave on it, and how the next one finds that: `spec-thread`.
- A session leaves one commit, or more when each can be judged by itself, and never rewrites those before it.
- A ticket has one branch that is merged, `<number>-<words>`, with its documents and its change. Factory brings it up to date with the branch that it merges into before a session, which undoes no sign-off, and pushes it after. On a conflict it does not start, and the ticket waits.
- Factory opens the pull request, as a draft, once there is something to judge: a design too. When a review leaves nothing to fix, it takes the draft mark off: a person can merge.
- `factory start` and `factory status` first close each ticket whose pull request was merged, whichever branch it went into, unless it has parts that are open.
- It can start by itself when it is `factory:ready`, and all that blocks it is closed.

## Background

A question whose answer others build on is a `chore` that starts at `explore`. Others need no ticket.

NOTE: this document is in a good direction but to be iterated on; clarity, simplicity, validated
