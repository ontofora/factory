---
status: draft
because: [req-work-split, req-person-signs-off]
---

# When a ticket is split

A session that finds its ticket too big stops, and proposes the parts in its handoff: of each, what is wanted and what blocks it. For now, factory creates no tickets. A person settles the parts in a chat, where the `to-tickets` skill creates them.

- The ticket becomes their parent, and keeps what was agreed for all. A person closes it when they are done.
- Its documents are merged first. Each part then starts from the main branch, and is merged there.
- Parts that are not safe to merge alone go to a feature branch, `feature/<number of the parent>-<words>`. When that branch exists, the parts of that parent start from it and are merged into it, instead of the main branch. The branch is protected in the same way (`dec-approve-on-github`).
- Factory closes a part that is merged there, as GitHub does so only for the main branch.
- When the parts are done, the feature branch gets a pull request to the main branch, with a review of the whole.

## Background

Most splits happen early, in `explore`, `define` or `design`, with a person there. Agents that add tickets by themselves soon fill a board beyond what anyone can follow. Factory may create parts itself once we trust how it splits.

When too much is unknown to design, `explore` proposes tickets that each settle one question (similar to mattpocock's `wayfinder`).
