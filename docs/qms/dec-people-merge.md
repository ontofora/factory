---
status: draft
because: [req-person-signs-off, risk-agent-oversteps]
---

# Only a person's account can merge

We give factory an account of its own, and let GitHub refuse each merge and version tag that does not come from an administrator's, because that holds whatever an agent or factory does, and takes no approvals.

- Factory uses a GitHub App. It pushes the branches of tickets, opens pull requests and comments, and has no command to merge.
- Only administrators, who are people, can update `main` and `feature/**`, or make, move or delete a version tag (`v*`). For `main`, the project's `ci` has to pass too.
- A person merges, or tells the chat that they are in to do it, which then uses their account.

## Alternatives

- **An approval by a code owner:** an agent with an account of its own could then merge later. But it needs `CODEOWNERS`, rules on whose approval counts and when it lapses, and nobody can approve their own pull request.
- **A label or a setting of factory's:** factory would guard itself, and other agents would not be bound.

## Consequences

- An agent that uses a person's account is not bound by this. That is for a chat with that person there, never for work that goes on without them.
- A chain of tickets stops at each merge until a person is there.
- Renovate cannot merge by itself either. If we want that, it needs an exception.
- GitHub reads such rules from no file in a repository. A script of ours sets them, for each repository.
