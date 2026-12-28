---
status: draft
because: [req-work-split, need-thread-held]
---

# One ticket and one pull request per repository

We split a change through several repositories into a ticket for each, under one parent that holds what was agreed, because each repository has its own checks, releases and context.

## Alternatives

- **One session over all repositories:** it sees the whole change, but its context grows with each, and a person has to judge everything at once.
- **One ticket with several pull requests:** fewer tickets, but it cannot say that one part is done and another is blocked.

## Consequences

- What others use goes first, and each has to be safe to merge alone: add the new, move to it, then remove the old.
- When only a test of all together proves the change, one session gets them side by side and leaves a pull request in each.
- Factory works on a set of repositories, however they got there. It does not need `meta`.

NOTE: bit vague, to be refined

NOTE: coordinator will likely use meta; not clear yet who sets up worktrees/workspaces/branches and when
