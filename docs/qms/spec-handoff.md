---
status: draft
because: [req-ticket-is-enough, req-session-ends-clearly]
---

# The handoff

Every session ends with a comment on the ticket, or on the pull request once there is one. It is Markdown, as free as the work needs, and closes with a few lines for programs:

```yaml
stage: review
commit: 4f2a91c
next: design # a stage, or person
session: 7-4 # only from factory: `factory show` finds the rest by it
```

- The text says first what a person has to know or decide, then what the next session cannot find elsewhere, such as what was tried and did not work. It links to the rest.
- Without these lines, or without a handoff, a person says what is next by the stage label.
- An agent never sets `factory:ready`: that is how a person agrees.

A session leaves nothing else but its commits, and in factory a private record: the conversation, the cost and the versions.

## Background

It starts from [Matt Pocock's skill](https://github.com/mattpocock/skills) of that name: point to what is written elsewhere, and leave out secrets. His goes to a temporary file, for the next chat. Ours goes where anyone looks.

In factory the lead gives `next` and the text as PydanticAI's structured output, and factory fills in the rest.
