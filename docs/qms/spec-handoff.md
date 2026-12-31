---
status: draft
because: [req-ticket-is-enough, req-session-ends-clearly]
---

# The handoff

Every session ends with a comment on the ticket, also when there is a pull request, so that the thread is in one place (`spec-thread`). It is Markdown, as free as the work needs, and opens with:

```yaml
---
next: build
person: sign the three documents
stage: design
commits: 4f2a91c..9b1e0d2
checks: not run # or passed, failed
pull_request: https://github.com/owner/name/pull/8
session: 7-4
requests: 11
minutes: 12
cost: 0.24
---
```

Any agent gives the first four, as the `handoff` skill says, and at least one of `next` and `person`. Factory adds the others for its own sessions, and corrects what it knows better. Nothing breaks when one is missing.

- `next` is the stage that comes next. It is missing when nothing is left to do but what the person does.
- `person` is what a person has to do first. Without it, work goes on by itself, but never after `define` or `design`. Where it cannot go on, factory fills it in.
- The text says first what a person has to know or decide, then what the next session cannot find elsewhere, such as what was tried and did not work. It links to the rest.
- An agent never sets `factory:ready`: that is how a person agrees.
- In a ticket that is a file, these stand beside `author` and `created` (`spec-local-tickets`).

In factory, the handoff is the lead's last answer. When there is none, such as after a stop, or when something is still wrong, factory writes or completes it, and says so. `next` is then the same stage, and `person` says why.

## Background

It starts from [Matt Pocock's skill](https://github.com/mattpocock/skills) of that name: point to what is written elsewhere, and leave out secrets. His goes to a temporary file, for the next chat. Ours goes where anyone looks.
