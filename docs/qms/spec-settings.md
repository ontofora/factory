---
status: draft
because: [req-limits-hold, req-works-by-hand]
---

# Settings

A project needs none: factory runs its `just setup` and `just ci`.

The host has `~/.config/factory/config.toml`:

```toml
repositories = ["owner/name"]
model = "claude-agent:claude-opus-5-6"
requests = 100 # to the model, in one session
minutes = 60   # for one session
cost = 20      # dollars a day, for all sessions together
waiting = 5    # tickets that wait for a person, before no other starts
parallel = 1   # tickets that `factory start` works on at once

[review] # what differs in one stage
model = "claude-agent:claude-sonnet-5-6"
```

- Only the host decides on these, so that no project or agent raises its own.
- `claude-agent` is [Claude Code with your own login](https://pydantic.dev/docs/ai/models/claude-agent/). Any other model of PydanticAI works too. For both, the cost is what the provider's API charges for the tokens.
- One budget holds for a whole session, also when factory sends the lead back to repair something. Workers get a smaller part of it, so that they cannot use up what the lead needs.
- Factory keeps a few requests of it back. When the rest is used up, it asks the lead for its handoff, as it asks for a repair (`spec-session-judged`), and the ticket waits for a person.
- When no handoff comes, such as at a limit of a plan, factory writes it.
- `requests` and `minutes` bound one session. `cost` bounds a day: factory adds up the records of that day's sessions, before each start. It holds for every start, `waiting` only for work that starts by itself.
- Keys come from factory's own environment, which no session gets.

## Background

The numbers and models are examples. The defaults follow from the first real tickets.
