---
status: draft
because: [req-ticket-is-enough, req-rights-enforced, req-review-both-ways]
---

# Each stage starts fresh, from a handoff

We give each stage a new session, which gets the ticket, the branch and the handoffs, and never the conversation before it, because rights then stay the same while an agent works, a review has fresh eyes, and anyone can go on.

## Alternatives

- **One session through all stages:** the agent keeps what it learned, but its rights have to change halfway, and it would lead the review of its own work.
- **Go on with the saved conversation after a question or a finding:** saves reading again. But models do worse when a task reaches them [in pieces](https://arxiv.org/abs/2505.06120), or after [two or three failed repairs](https://arxiv.org/abs/2506.18403), and a workspace is gone by then.
- **Durable execution:** lets a run survive a restart of its process. It would save one stage at most, and still need the workspace back.

## Consequences

- Every session sees the same: the ticket, what people wrote, the handoffs, the branch and the repository.
- Fresh eyes are then up to the skill: a review reads the handoff of a `build` last, as a claim to check.
- A crash costs one stage at most: factory takes out each commit as it goes.
- What factory itself finds wrong at the end of a session goes back to the same lead, twice at most: it still knows why it did what it did (`spec-session-judged`). A finding of a review starts a fresh session.
