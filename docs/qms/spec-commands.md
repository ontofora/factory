---
status: draft
because: [req-overview, req-ticket-is-enough]
---

# Working with factory

| Command | Does |
| --- | --- |
| `factory status` | shows what runs, what waits for you and why, and what can start, in all repositories |
| `factory start <ticket>` | works on a ticket until it is a person's turn |
| `factory start` | does so for each ticket that can start, and ends when there is none |
| `factory stop <ticket>` | ends its session, takes out what was committed, removes the workspace, and leaves the ticket waiting |
| `factory show <ticket>` | shows its sessions: how each ended, what it cost, and where its record is |

With `start <ticket>`:

- `--chat` lets you talk with the lead in the terminal. Its questions come to you at once, each commit is on the ticket's branch in factory's clone for you to open, and it ends with the same handoff.
- `--stage <name>` starts at that stage. With it, a pull request or a sentence can take the place of a ticket, such as to review a change by Renovate.
- `--web` and `--no-web` override what the stage has.
- It needs `factory:ready`, or asks for it in a terminal.

A ticket is written `owner/name#5`, or `5` inside a clone of its repository. `--json` gives the same to a program, such as a coordinator.

You write and answer tickets on GitHub or in an editor, and judge a change in its pull request.

A piece of work goes like this:

1. You settle what is wanted: in a chat with factory or another agent, or in rounds of questions on the ticket.
2. You set `factory:ready`, or call `factory start`.
3. Factory works until it is your turn, and its handoff says for what.
4. You answer, sign off or merge.

At any time you or another agent can do a stage by hand, with the same skill, such as `/stage-2-design 7` in Claude Code, and hand it over (`spec-handoff`).
