---
status: draft
because: [req-rights-enforced, risk-part-gives-way]
---

# PydanticAI Harness runs the sessions

We build on PydanticAI Harness, because it has what happens inside a session: tools, skills, workspaces, subagents with their own model and budget, and saved conversations. Factory adds what lies between sessions.

## Alternatives

- **Claude Code without a person, or in its cloud:** closest to what we want, but tied to one vendor. We do use it as [a model of the harness](https://pydantic.dev/docs/ai/models/claude-agent/), without its tools and settings.
- **Pax**, the chat built on the harness: made for a person at the keyboard. Its local small VM has an open network and gets the GitHub token, and a caller cannot tell a finished session from one out of budget.
- **GitHub Agentic Workflows:** another way to run a harness agent, not another harness (`dec-one-command-any-host`).

## Consequences

- Factory's own part stays small: tickets, workspaces and git, the checks, and what comes next. What the harness gains, we drop.
- We start with its **Coder** and **Researcher**, and put together other agents from its [capabilities](https://pydantic.dev/docs/ai/capabilities/overview/) where those fit a stage better.
- Skills and prompts stay plain Markdown such as `SKILL.md`, so that Claude Code and others can use them too (`dec-skills-for-any-agent`).
