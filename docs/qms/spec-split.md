---
status: draft
because: [req-work-split, req-person-signs-off]
---

# When a ticket is split

Any session can propose to split. Inside factory, the lead gives the parts and their order as data beside its handoff. When a person sets `factory:ready` on that, factory creates the parts, linked but not ready:

- The ticket becomes their parent, and keeps what was agreed for all. Factory closes it when they are done.
- Its documents are merged first. Each part then starts from the main branch, and is merged there.
- Parts that are not safe to merge alone start from the branch of the parent, and are merged into that. Factory closes each when that happens. At the end, the whole goes through `review`.

## Background

When too much is unknown to design, `explore` proposes tickets that each settle one question. The parent keeps what was agreed and what is still foggy.
