---
status: active
because: [need-judge-not-type, req-workspace-closed]
---

# Factory is a command that runs on any host

We make factory one command that works until it is a person's turn and then ends, because a person, an agent, a timer and a GitHub workflow can all start that, and no server has to be kept up.

The agents run in factory's process on the host, with the keys. Their tools act on the files and commands in the workspace, which has no keys. PydanticAI's workspaces are made for this.

| Host | Good for | Mind |
| --- | --- | --- |
| a laptop | a chat, and work that you wait for | it sleeps |
| our machine that is always on | work that nobody watches | a timer starts it |
| a GitHub workflow | a team, or no machine of your own | at most six hours, small VMs are unsupported, and on a public repository anyone can read its logs and artifacts |

We start on our own machines, then try a `review` in a workflow of a private repository. More than that has to wait there until factory can keep locks and the budget of a day outside the host.

## Alternatives

- **[GitHub Agentic Workflows](https://pydantic.dev/docs/ai/harness/gh-aw/) as the host:** can run a PydanticAI agent and holds back its keys and output. But no containers run inside, and rights would have to be written a second time, as a workflow for each stage. It can use our skills, as any other agent can.
- **A server with webhooks:** quicker than asking GitHub each minute, but it needs a public address.
- **The agent inside the workspace:** simpler to move, but it brings the keys there.

## Consequences

- What differs between hosts is where tickets, workspaces and records are kept. Each is behind an interface, and for workspaces that is PydanticAI's own.
- Factory does not start without a private place for its records, or when commands could reach its keys. Where the host itself is closed and has no keys, as in GitHub Agentic Workflows, PydanticAI's local workspace is enough.
- Each repository has one host that picks up tickets by itself. A session locks its ticket there, and the next `factory start` cleans up after a crash.
- In a workflow all stages follow in one job, as labels set there start no other.
- Factory checks who set `factory:ready`, and that the ticket and branch did not change since (`req-person-signs-off`).
