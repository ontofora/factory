# Architecture

What each file is responsible for, and how they work together: enough to find where a change belongs, and what else it touches. How one works inside is told in its code and comments.

## How they work together

Planned for the first session: the code follows it, or changes it here.

`cli` reads a command, and shows the events that the others log (`spec-commands`): they all use Logfire's API for that, and none prints. `work` takes a ticket through its sessions, and is the only one that knows the order of things:

1. It locks the ticket on the host, and asks `tickets` for it and `stages` for what the stage may do. The lock ends with the process, so a crash leaves none.
2. `repository` brings factory's own clone up to date and makes the ticket's branch.
3. `workspace` opens a new small VM with the branches of the ticket and its thread in it (`spec-thread`), and `session` lets the lead work there. After each tool call, `repository` takes new commits out into the clone.
4. When the lead is done, `work` judges the branch (`spec-session-judged`), with the checks in a second new workspace. What is wrong goes back to the lead, as a further run with the same messages and usage.
5. `repository` pushes, `pull_requests` opens one, and `tickets` gets the handoff.

| Only | Knows |
| --- | --- |
| `tickets/` | where tickets are kept: files now, GitHub later, behind one interface |
| `stages` | what each stage may change, whether it has the web, and what comes after it: one table of data |
| `session` | PydanticAI: the lead, its workers, skills, limits and record |
| `workspace` | smolvm: all others get PydanticAI's `WorkspaceBackend`, so that a local folder can take its place |
| `repository` | git: factory's clone, and commits in and out of a workspace |
| `pull_requests` | GitHub's: opens one, and reads what people wrote in it. It becomes a folder like `tickets/` when a second forge comes |
| `settings` | the host's configuration and folders |

What a lead is told is Markdown, not code: the skills, and one short file with what is different in factory: what its stage may change, that it commits but does not push, and that it writes the text of the pull request to `pull-request.md` in the ticket's folder.

Tests put something else in three places: tickets as files in a temporary folder, PydanticAI's `FunctionModel` for the model, and its local workspace for the small VM.

<!-- generated: `just fix` writes all from here on -->

## Files

| File | Responsible for |
| --- | --- |
| `src/ontofora_factory/__init__.py` | The ontofora-factory package. |
