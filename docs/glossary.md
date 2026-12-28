# Glossary

The words that mean something particular in this project, without implementation details. Code, documents and commits use them.

**Ticket**:
One piece of work: what is wanted, and how to tell that it is done. It ends; what was agreed on the way lives on in `docs/qms/`.
_Avoid_: issue, task

**Session**:
Work on one **ticket**, from its start until there is something for a person to judge. One ticket can span many sessions.
_Avoid_: run, which in PydanticAI is one call of an agent; job

**Stage**:
The part of the work that a **ticket** is in, by the kind of result it leaves, such as a design.
_Avoid_: step, phase

**Workspace**:
Where the files of a **session** are and its commands run, as in PydanticAI.
_Avoid_: sandbox, unless it isolates

**Rights**:
What an agent can reach and change, whatever it is told.
_Avoid_: role

**Coordinator**:
The agent that a person talks to. It starts, watches and stops **sessions** for them, across repositories.

**Orchestrator**:
The agent that leads one **session**. It does the work itself, or hands parts of it to **workers**.

**Worker**:
An agent that does work for an **orchestrator**, such as the PydanticAI Harness' built-in [Coder](https://pydantic.dev/docs/ai/harness/coder/) or [Researcher](https://pydantic.dev/docs/ai/harness/researcher).

**Sign-off**:
A person's agreement to exact content, such as a merge. When the content changes, it no longer counts.
_Avoid_: approval
