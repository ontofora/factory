---
status: draft
because: [need-judge-not-type, req-rights-enforced]
---

# PydanticAI Harness runs the sessions

We build on PydanticAI Harness, because it has what happens inside a session: tools, skills, workspaces, subagents with their own model and budget, and saved conversations. Factory adds what lies between sessions.

## Alternatives

**Claude Code without a person:** able, but tied to one vendor, and what it allows on a subscription may change. The harness offers it as a model too, which we have not tried.

## Consequences

- Its **Coder** and **Researcher** do the work. We write an agent of our own only where they fall short.
- Skills and prompts stay plain Markdown such as `SKILL.md`, so that Claude Code and others can use them too (`req-works-by-hand`).
