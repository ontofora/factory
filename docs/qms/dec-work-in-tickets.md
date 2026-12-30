---
status: draft
because: [need-thread-held, req-overview, risk-part-gives-way]
---

# Work lives in tickets, agreements in documents

We keep each piece of work in a ticket, and what stays true of the product after it in `docs/qms/`, because a ticket is finished one day and an agreement has to outlive it.

Where tickets are kept is behind one interface that names no tracker. We start with Markdown files on the host itself, where our tickets are today. GitHub issues follow with unattended work, which needs their labels and accounts. Both pass the same tests.

## Alternatives

- **Only GitHub:** simpler, but the interface would take its shape, and work that is not public yet has no place.
- **Files in the repository:** each branch has its own copy of them, and each change of state is a commit.

## Consequences

Pull requests are not tickets, and get an interface of their own. Conversations stay with factory, out of what others can read. What a session cost is in its handoff.
