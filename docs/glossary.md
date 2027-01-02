# Glossary

The words that mean something particular in this project, without implementation details. Code, documents and commits use them.

## Work

**Ticket**:
One piece of work: what is wanted, and how to tell that it is done. It ends; what was agreed on the way lives on in `docs/qms/`.
_Avoid_: issue, task

**Stage**:
A kind of work on a **ticket**, named after what it does, such as `design`. It says what is left at the end, and which **rights** go with it.
_Avoid_: step, phase

**Session**:
The work of one **lead** in one **stage**, until it leaves a result. A **ticket** takes one or more.
_Avoid_: run, which in PydanticAI is one call of an agent; job

**Budget**:
The model requests, minutes and dollars that one **session** may use, its **workers** included.
_Avoid_: limit, for the whole of it

**Checks**:
What a project itself runs to see whether a change is sound: its `just setup` and `just ci`.

**Handoff**:
What a **session** writes on the **ticket** for whoever goes on: a person, or an agent that knows nothing else of it.
_Avoid_: summary, report

**Thread**:
All that people and **sessions** left on a **ticket**, its branches and its pull request. Enough to go on from.
_Avoid_: history, context

## Who

**Coordinator**:
The agent that a person talks to about all their work, such as a Claude Code or Pax chat in a **multirepo**. It writes **tickets** with them, and uses factory's commands for them.

**Lead**:
The agent that a **session** starts with. It does the work itself, or hands parts of it to **workers**.
_Avoid_: orchestrator, which mattpocock defines as the program that starts sessions

**Worker**:
An agent that does work for a **lead**, such as the PydanticAI Harness' built-in [Coder](https://pydantic.dev/docs/ai/harness/coder/) or [Researcher](https://pydantic.dev/docs/ai/harness/researcher).

## Where

**Host**:
The machine that factory itself runs on, such as a laptop. It has the keys, and makes the **workspaces**.
_Avoid_: runner, server, box

**Workspace**:
Where the files of a **session** are and its commands run, as in [PydanticAI](https://pydantic.dev/docs/ai/core-concepts/workspace/). It is made for that session, and thrown away after it.
_Avoid_: sandbox; for a folder of repositories, see **multirepo**

**Multirepo**:
A repository that lists others, which [`meta`](https://github.com/gitkb/meta) manages.
_Avoid_: workspace

## Bounds

**Rights**:
What an agent can reach and change, whatever it is told.
_Avoid_: role

**Sign-off**:
A person's agreement to exact content, such as a merge. When the content changes, it no longer counts.
_Avoid_: approval
