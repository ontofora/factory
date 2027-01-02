---
status: draft
because: [req-overview, req-ticket-is-enough]
---

# Working with factory

| Command | Does |
| --- | --- |
| `factory start <ticket>` | works on a ticket until it is a person's turn |
| `factory start` | does so for each ticket that is ready, one after the other, and ends when there is none |
| `factory status` | shows what runs, what waits for you and for what, and what can start, in all repositories |
| `factory status <ticket>` | shows its sessions: how each ended, what it cost, and where its record is |
| `factory stop <ticket>` | ends its session, as Ctrl-C does: the commits are kept, and the ticket waits for you |

- A ticket is written `owner/name#5`, or `5` inside a clone of its repository.
- `start <ticket> --stage <name>` starts at another stage than the one the ticket is in. Without either, factory names the stages and stops.
- So far, there is only `factory start 5`, inside a clone, with or without `--stage`.

Who calls `start <ticket>` agrees that it starts. The coordinator asks the person first, as it does for any command that matters. Work that starts by itself needs `factory:ready` (`spec-ticket`).

However it starts, factory sets the ticket to `factory:running` and locks it on the host. A second start of the same ticket is refused. It also refuses when your own clone has something on the ticket's branch that is not committed or not pushed, as it would miss that.

Different tickets can run at the same time, also of one repository, as each has its own branch and workspace. For two at once, start factory twice.

**It prints** one line for each step, with the time: the workspace is ready, a commit came out, the checks passed or failed, the work was sent back, the pull request and its link. At the end comes the whole handoff, as it is on the ticket.

- These lines are [Logfire](https://pydantic.dev/docs/logfire/) events. With a `LOGFIRE_TOKEN` in factory's environment, they also go there, with the whole conversation. Without one, they stay on the host.
- The exit code is 0 when a session left its handoff, whatever that says, and 1 when it did not start or factory had to write the handoff.

**Ctrl-C** keeps the commits and leaves a handoff, as does closing the terminal. With `nohup`, factory goes on without one.

A piece of work goes like this:

1. You settle what is wanted in a chat, or in rounds of questions on the ticket.
2. You call `factory start`, or set `factory:ready`.
3. Factory works until it is your turn, and its handoff says for what.
4. You answer, sign off or merge.

At any time you or another agent can do a stage by hand, with the same skill, such as `/stage-2-design 7` in Claude Code, and hand it over (`spec-handoff`).

## Background

To talk with an agent, use Claude Code or another chat with the same skills. A chat inside factory's bounds may come later, on PydanticAI's Pax.
