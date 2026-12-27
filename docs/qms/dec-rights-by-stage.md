---
status: draft
because: [req-rights-enforced, need-judge-not-type]
---

# Rights come from the stage

We give a session its rights by the stage that its ticket is in, because what may change depends on what is being decided, not on who does it. Coordinator, orchestrator and worker only say who works for whom.

A worker gets the rights of its session, or fewer. Rights are about:

- **the workspace:** none, to read, or to write;
- **the web:** yes or no;
- **which files may change;**
- **the budget:** requests, tokens and time.

## Alternatives

**Roles such as reader, writer and tester:** each new kind of work asks for another, and they fix beforehand how an orchestrator divides its work.

## Consequences

- No agent can publish: factory commits, pushes and comments.
- A shell can write any file in its workspace. So factory compares what changed with the stage before it accepts it.
- A session with the files of a private repository gets no web, nor does any of its workers, as they could pass them on. Research for it is a session without those files.
- A worker can write a long answer to a file and return a summary, so that the next one can read all of it.

NOTE: to be refined as we dig into what PydanticAI offers
