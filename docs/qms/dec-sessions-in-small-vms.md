---
status: active
because: [req-workspace-closed, req-checked-apart, risk-part-gives-way]
---

# Each session gets a small VM of its own

We run each session in a [smolvm](https://github.com/smol-machines/smolvm) machine through [PydanticAI Harness](https://pydantic.dev/docs/ai/harness/smol-sandbox/), because it was the only candidate in our trial that ran a project's containers while keeping the network around it out of reach.

## Alternatives

- **BoxLite:** a small VM too, and the closest second. The harness can limit its network by itself, and it also refuses other sites on the servers of an allowed one. But its published version runs no containers, and it does not run on Python 3.15.
- **Docker:** as fast, and as closed behind a proxy of ours. But it runs no containers inside without rights that open the host. Without root (rootless), we did not try it.
- **Bubblewrap, or the machine itself:** agents can read the files around them.
- **OpenSandbox:** filters the network well, but is a server to keep up that controls Docker. Not tried.
- **Hosted sandboxes:** private files would leave our machines.

## Consequences

- Factory makes the machine with smolvm's own SDK, and hands it to the harness, which itself can only switch the network on or off. We check this again when we build it.
- It reaches only the names that we list, mostly package registries. That stops no leak: registries accept uploads, and other sites on the same servers can be reached.
- Repositories go in and come out as git bundles, with the commits of the agent. The agent never touches a repository on the host.
- A session starts from a copy of a machine that has the project's tools and caches. A review and the checks each get another copy.
- Factory labels its machines and removes those left behind, as a machine outlives a crash.
- smolvm is an alpha that changes weekly. We pin it, from 1.45.8 on at least, which [fixed ways out of the VM](https://github.com/smol-machines/smolvm/issues/2223).
- Where no small VM can run, such as on some GitHub runners, another closed [workspace of PydanticAI](https://pydantic.dev/docs/ai/core-concepts/workspace/) can take its place. Checks that need containers then run in the project's CI.
- We look at BoxLite again when it runs containers and Python 3.15.

## Background

The trial ran on a laptop with smolvm 1.43.0. The fixed version, the host that is always on, and a reboot are still to be tried.
