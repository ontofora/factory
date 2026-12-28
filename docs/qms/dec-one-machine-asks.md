---
status: draft
because: [need-thread-held, req-overview]
---

# Unattended work starts on one machine of our own

We first run what nobody watches on one machine that is always on, and steer it from any other over SSH with the same commands, because work then goes on while a laptop sleeps, and nothing has to be reachable from outside.

## Alternatives

- **GitHub's runners**, through its agent workflows: no machine to keep up, but agents there cannot start containers. We want to grow into them, a review first.
- **Webhooks:** quicker than asking GitHub each minute, but they need a public address.

## Consequences

- A laptop can still run a session that a person starts there. Only the one machine picks up tickets by itself.
- A person starts a ticket by a command, or by the label `factory:ready`. Factory looks at who set the label, and stops when the text has changed since.
- Nothing in factory may count on that machine, so that GitHub's runners can join later.
