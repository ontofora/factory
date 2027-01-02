---
status: draft
because: [req-limits-hold, req-works-by-hand]
---

# Settings

A project needs none: factory runs its `just setup` and `just ci`.

The host has `~/.config/factory/config.toml`:

```toml
repositories = ["owner/name", "~/code/other"] # tickets as GitHub issues, or as files in that clone
model = "claude-agent:claude-opus-5-6"

# what one session may use, with its workers: it stops at the first that is used up
requests = 100 # to the model
minutes = 60
cost = 5       # dollars

domains = ["go.dev", "golang.org"] # what sessions may reach too, each with its subdomains
cost_per_day = 20 # dollars, for all sessions together
waiting = 5 # tickets that wait for a person, before no other starts

[review] # what differs in one stage
model = "claude-agent:claude-sonnet-5-6"
```

- Factory refuses a setting that it does not know. So far it knows `model`, `base_url`, `requests`, `minutes`, `cost` and `domains`.
- Only the host decides on these, so that no project or agent raises its own.
- `claude-agent` is [Claude Code with your own login](https://pydantic.dev/docs/ai/models/claude-agent/). Any other model of PydanticAI works too, such as `zai:glm-5.4`, and `base_url` is for a provider at another address than its usual one.
- For all models, the cost is what the provider's API charges for the tokens. Where no price is known, factory says so, and `cost` bounds nothing.
- A handoff says what a session did use, in the same words. With its last request, a lead gives its handoff. One worker may use a quarter of the requests and the cost.
- A repair (`spec-session-judged`) may take ten requests, ten minutes and a dollar more, so that work can still be committed when the budget is used up.
- A project's setup or checks are stopped after half an hour, as they then hang.
- When no handoff comes, such as at a limit of a plan, factory writes it.
- For `cost_per_day`, factory adds up the records of that day's sessions, before each start. It holds for every start, `waiting` only for work that starts by itself.
- `domains` adds to factory's own list, of where most tools and packages come from (`dec-sessions-in-small-vms`).
- Keys come from factory's own environment, which no session gets. It reads no `.env`, as that belongs to the project: `uv run --env-file` does.

## Background

The numbers and models are examples. The defaults follow from the first real tickets.
