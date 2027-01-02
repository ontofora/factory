---
status: draft
because: [req-works-by-hand, req-ticket-is-enough]
---

# Factory publishes the skills that it works by

We write each stage, and the ways of working it uses, as skills in factory's repository, which a project can copy and change, because any agent can then follow the same process without factory.

There are two sorts of "workflow" skills, beside the "domain" skills specific to what a project is made with:

- **a stage**, such as `stage-3-build`: what it starts from, may change and leaves, and which skills help. Only a person or factory calls it, never an agent by itself;
- **a way of working**, such as `tdd`: used by stages, and by itself.

## Alternatives

- **In `template`:** each project gets them, but `template` then depends on factory, and other projects are left out.
- **[Matt Pocock's](https://github.com/mattpocock/skills) as they are:** many expect his own setup and documents, or a person who answers. We copy those that do not, and adapt some, under his names.
- **Only inside factory:** no other agent sees them.

## Consequences

- A project copies them with `npx skills add ontofora/factory --no-lockfile`, for Claude Code and others at once. Without the lock file, an update never overwrites what the project changed, but nothing proposes one either.
- Factory uses a project's skill if there is one of that name, and its own otherwise.
- It reads them, `AGENTS.md` and the conventions from the main branch, so that no change loosens its own review.
- A session is given the skill of its stage, and that of the handoff. It sees the name and description of the project's own skills, and of those ways of working that its stage names, and opens one when it needs it.
- Skills name no workspace, right or budget: factory adds those.
- The names of stages start with `stage-`, as `/review` and `/design` exist in other agents, and a number, so that a menu shows them in order.
