---
status: draft
because: [req-rights-enforced, req-session-ends-clearly, need-judge-not-type]
---

# A stage sets the rights, and the order is mostly free

We describe each stage by what it leaves, what it may change and who judges that, because this depends on what is being decided, not on who does it. We fix only few steps between stages, because real work skips some and goes back.

A stage is a skill, which any agent can follow, and a few settings, which only factory enforces: access to the workspace, the web, and which files may change.

## Alternatives

- **Roles such as reader, writer and tester:** each new kind of work asks for another, and they fix beforehand how a lead divides its work.
- **A state machine for all of it:** needs a rule for each stage that real work skips, and for each way back.
- **PydanticAI's agent specs:** describe an agent, not who judges its work, and one from a project can give itself another workspace or a secret.

## Consequences

- A session proposes the next stage. Only factory changes it, and the rights with it.
- A worker gets the rights of its session, or fewer. How a lead divides the work is up to the lead.
- No agent can publish: it commits in its workspace, and only factory pushes and comments.
- A shell can write any file in its workspace. So factory compares what changed with the stage before it accepts it.
- The harness's tools to search and read the web run on the host. So without the web, factory leaves those out too, and does not only close the network of the workspace.
- Design may write interfaces in code. A list of files cannot tell those from behaviour: the person who signs off does.
- Stages and types of a project's own wait until a real ticket needs one.
