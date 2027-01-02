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

It describes behaviour, and names files only in the background: a ticket waits while the code moves. The type says what the work means for what was agreed, and so what the last handoff links to:

| Type | What was agreed | Links to |
| --- | --- | --- |
| `feature` | is new, or changes | the requirement, who agreed to it, and the test that shows it |
| `bug` | stands, but the product does not keep to it | the change that caused it if known, and a test that failed before and passes now |
| `chore` | stands, though a decision on how may change | the change, or what was found out |

The type does not choose the stage: a bug whose cause is clear starts at `build`. A question whose answer others build on is a `chore` that starts at `explore`. Other questions need no ticket.

These labels are factory's, and say whose turn it is. A tracker with states of its own can use those instead:

| Label | Says |
| --- | --- |
| none of these | nobody agreed to start yet |
| `factory:ready` | a person agreed that a session starts by itself |
| `factory:running` | a session is working on it |
| `factory:waiting` | it is a person's turn: the last handoff says for what |
| `factory:stage:<name>` | the stage that runs or comes next. Without one, only the merge is left, or nobody chose |

- It can start by itself when it is `factory:ready`, and all that blocks it is closed.
- `factory:ready` counts when a person who may write to the repository set it, and nobody changed the text, or pushed to the branch, after that. Otherwise the ticket waits.
- `factory start` and `factory status` first close each ticket whose pull request was merged, whichever branch it went into, unless it has parts that are open.

What people and agents leave on it is in `spec-thread`.

## Background

NOTE: this document is in a good direction but to be iterated on; clarity, simplicity, validated
