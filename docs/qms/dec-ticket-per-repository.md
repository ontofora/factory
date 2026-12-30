---
status: draft
because: [req-work-split, need-thread-held]
---

# One repository for each ticket

We let a ticket and its sessions change one repository, and split what spans several into a ticket for each, because each has its own checks, releases and context.

## Alternatives

- **One session that changes them all:** it sees the whole change, but a person has to judge everything at once, and one part cannot be done while another is blocked.
- **`meta` inside factory:** gives worktrees in a set, but those point to the host, so they do not work in a workspace.

## Consequences

- A parent holds what was agreed for all parts, when there is anything to agree. It can be in any of the repositories.
- What others use goes first, and each is best safe to merge alone: add the new, move to it, then remove the old. Where that cannot be, a feature branch gathers the parts (`spec-split`).
- When a ticket needs a release, that release is a ticket too, for a person, and blocks it.
- A session can get other repositories beside its own, to read or to test with: those that the ticket names, at their main branch or at the branch or release that it says. A change that they need is a finding.

Who does what:

| Who | Does |
| --- | --- |
| coordinator | sees in the multirepo what a change touches, and proposes the tickets and their order |
| person | agrees that each starts |
| factory | keeps clones of its own; fetches before each session, makes the ticket's branch at the first, and puts a copy in the workspace |
| lead | commits in the workspace |
| factory | takes the commits out, pushes, and opens the pull request |

In a person's checkout, factory touches only tickets that are files. It does not know `meta`. For work by hand, `meta` makes the worktrees.
