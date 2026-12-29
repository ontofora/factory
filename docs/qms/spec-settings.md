---
status: draft
because: [req-limits-hold, req-works-by-hand]
---

# Settings

Factory needs none for a project that has `just setup` and `just ci`. A project can say otherwise in `factory.toml`, read from its main branch:

```toml
setup = "npm ci"
check = "npm test"
keep = ["eslint.config.js"] # only changes when the ticket names it, as what factory knows already
```

The host has `~/.config/factory/config.toml`, or the file that `FACTORY_CONFIG` names, such as in a workflow:

```toml
repositories = ["owner/name"]
parallel = 1 # sessions at once, each of another ticket
waiting = 5  # tickets that wait for a person, before no other starts
cost = 20    # dollars a day

[session]
model = "anthropic:claude-opus-5-6"
requests = 100
minutes = 60

[session.review] # what differs in one stage
model = "anthropic:claude-sonnet-5-6"
```

- Only the host decides on repositories, models and budgets, so that no project or agent raises its own.
- What workers use counts for their session. Time in which it waits for you in a chat does not.
- When the budget of a session runs out, the lead gets one last request for its handoff, and the ticket waits for a person.
- At a limit of the model's provider, such as Anthropic's for five hours, factory keeps the commits and writes the handoff itself. The ticket stays `factory:ready`, and starts no sooner than the reset.
- Keys come from factory's own environment, which no session gets.

## Background

The numbers and models are examples. The defaults follow from the first real tickets.
