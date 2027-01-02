---
status: draft
because: [req-checked-apart, req-rights-enforced]
---

# What factory judges

At the end of a session, factory looks whether:

1. there is a handoff, a text for the pull request when anything changed, and nothing is uncommitted;
2. the commits that it found are still there, and only files changed that the stage may change (`spec-stages`), as far as paths tell: a `design` may change any, as the person who signs it sees whether code has behaviour. What counts is how the files end up: a commit can undo what one before it did;
3. before a `review` or a `merge`, the project's checks pass on a clean copy. Any other handoff with commits says that they did not run.

What is wrong goes back to the same lead, twice at most, with a few more requests for each (`spec-settings`). After that the ticket waits for a person.

**Commits are pushed** whenever the second holds, also when a session fails or is stopped, so that a person can see them. When it does not hold, they stay in factory's clone, and the handoff says where. The next session starts from what was pushed. A commit made after factory looked is left out.

**A `review` starts only on a commit whose checks passed**, whoever made it, or whose failure a person accepted:

- Factory runs them first when it has not yet. When they fail, `build` is next.
- When the lead of a `build` cannot make a check pass, such as when a service is down, it asks for a person in its handoff. They take the cause away and start `build` again, or accept the failure with `--stage review`.
- That counts only for a failure that factory reported on that commit. The review hears of it.
