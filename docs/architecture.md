# Architecture

What each file is responsible for, and how they work together: enough to find where a change belongs, and what else it touches. How one works inside is told in its code and comments.

## How they work together

`cli` reads a command, puts together what it needs, and shows the events that the others log (`spec-commands`): they all use Logfire's API for that, and none prints. `work` takes a ticket through a session, and is the only one that knows the order of things:

1. It locks the ticket on the host, and asks `tickets` for it and `stages` how factory runs its stage. The lock ends with the process, so a crash leaves none.
2. `repository` brings factory's own clone up to date and makes the ticket's branch.
3. `workspace` opens a new small VM. From here on, Ctrl-C ends the session in order. The branches of the ticket go in, and its thread (`spec-thread`), and `lead` has an agent work there, by the skills of the main branch. After each tool call, `repository` takes new commits out into the clone, under a ref of that session.
4. When the lead answers, `handoff` reads it and `judge` looks at the branch, and before a `review` or a `merge` runs the checks in a second new workspace. What is wrong goes back to the lead, which still knows what it did.
5. `repository` pushes, `pull_requests` opens one or updates its text, and only then `work` completes the handoff, with what came of that. `tickets` gets it, then the record.

Whatever fails from the third step on, the fifth still comes. What cannot be published is in the handoff, and the ticket and the record are each tried when the other fails. A `RefusedError` says what a person has to put right: until the third step, it ends the command, and the ticket and the remote are as they were.

| Only | Knows |
| --- | --- |
| `tickets/` | where tickets are kept: files now, GitHub later, behind one interface |
| `stages` | the stages, and what factory lets each of them do. One table of data; a stage that is not in it is done by hand |
| `agents/lead` | PydanticAI's agents: the lead, its workers, skills, limits and conversations |
| `agents/models` | PydanticAI's models and their providers |
| `workspace` | smolvm: all others get PydanticAI's `Workspace`, so that a local folder can take its place. What comes out of one comes through here, limited in size and fit to show |
| `git/repository` | factory's clone, and commits in and out of a workspace |
| `git/commands` | how `git` and `gh` run: without a terminal, and not forever |
| `git/pull_requests` | GitHub's. It becomes a folder like `tickets/` when a second forge comes |
| `process` | how factory itself runs: its locks, and what Ctrl-C does |
| `settings` | the host's configuration and folders |

What a lead is told is Markdown, not code: the skills, and in `agents/prompts/` what factory adds to them: `everyone.md` for each agent that works on the files, `lead.md` for the lead alone, and `repair.md` for when its work goes back.

Tests put something else in three places: PydanticAI's `FunctionModel` for the model, its local workspace for the small VM, and a `dict` for the pull requests. `tests/bench.py` has them. Tickets and git are as they are, in a temporary folder.

<!-- generated: `just fix` writes all from here on -->

## Files

| File | Responsible for |
| --- | --- |
| `src/ontofora_factory/__init__.py` | Takes tickets through sessions of agents, up to what a person judges and merges. |
| `src/ontofora_factory/agents/__init__.py` | The lead of a session, its workers, and what they think with and are told. |
| `src/ontofora_factory/agents/lead.py` | The lead of a session, and its workers: all that factory knows of PydanticAI's agents. |
| `src/ontofora_factory/agents/models.py` | The provider and language model that the settings name. |
| `src/ontofora_factory/cli.py` | The `factory` command: puts together what a command needs, and prints what comes of it. |
| `src/ontofora_factory/git/__init__.py` | A repository on the host and on GitHub, and the way of commits between them and a workspace. |
| `src/ontofora_factory/git/commands.py` | Runs the programs of the host that factory needs: `git`, and `gh` with its user's login. |
| `src/ontofora_factory/git/pull_requests.py` | The pull requests of a repository on GitHub, with the `gh` login of whoever started factory. |
| `src/ontofora_factory/git/repository.py` | Factory's own clone of a repository, and the commits of a session on their way through it. |
| `src/ontofora_factory/judge.py` | What the work of a session has to hold to, whatever the lead says (`spec-session-judged`). |
| `src/ontofora_factory/process.py` | How factory runs as a process: one at a time where it has to, and stopped in good order. |
| `src/ontofora_factory/refusal.py` | The error of what a person has to put right. |
| `src/ontofora_factory/settings.py` | What the host decides (`spec-settings`), and where factory keeps its own files. |
| `src/ontofora_factory/stages.py` | The stages of a ticket, and what factory lets each of them do (`spec-stages`). |
| `src/ontofora_factory/text.py` | Text that comes out of a workspace, made fit to show. |
| `src/ontofora_factory/tickets/__init__.py` | Where tickets are kept, behind one interface that names no tracker (`dec-work-in-tickets`). |
| `src/ontofora_factory/tickets/files.py` | Tickets as Markdown files in one clone (`spec-thread`). |
| `src/ontofora_factory/tickets/frontmatter.py` | Markdown that opens with YAML between two lines of `---`, as tickets and handoffs do. |
| `src/ontofora_factory/tickets/handoff.py` | What a session leaves on its ticket for whoever goes on (`spec-handoff`). |
| `src/ontofora_factory/work.py` | One ticket through a session, from lock to handoff: the only place that knows the order. |
| `src/ontofora_factory/workspace.py` | The small VM that a session works in, and how to set up any workspace and run scripts in it. |

What uses what:

```mermaid
graph TD
    src/ontofora_factory/agents/lead.py --> src/ontofora_factory/settings.py
    src/ontofora_factory/agents/lead.py --> src/ontofora_factory/stages.py
    src/ontofora_factory/agents/models.py --> src/ontofora_factory/refusal.py
    src/ontofora_factory/agents/models.py --> src/ontofora_factory/settings.py
    src/ontofora_factory/cli.py --> src/ontofora_factory/agents/models.py
    src/ontofora_factory/cli.py --> src/ontofora_factory/git/pull_requests.py
    src/ontofora_factory/cli.py --> src/ontofora_factory/git/repository.py
    src/ontofora_factory/cli.py --> src/ontofora_factory/refusal.py
    src/ontofora_factory/cli.py --> src/ontofora_factory/settings.py
    src/ontofora_factory/cli.py --> src/ontofora_factory/stages.py
    src/ontofora_factory/cli.py --> src/ontofora_factory/tickets/files.py
    src/ontofora_factory/cli.py --> src/ontofora_factory/work.py
    src/ontofora_factory/cli.py --> src/ontofora_factory/workspace.py
    src/ontofora_factory/git/pull_requests.py --> src/ontofora_factory/git/commands.py
    src/ontofora_factory/git/repository.py --> src/ontofora_factory/git/commands.py
    src/ontofora_factory/git/repository.py --> src/ontofora_factory/process.py
    src/ontofora_factory/git/repository.py --> src/ontofora_factory/refusal.py
    src/ontofora_factory/git/repository.py --> src/ontofora_factory/workspace.py
    src/ontofora_factory/judge.py --> src/ontofora_factory/git/repository.py
    src/ontofora_factory/judge.py --> src/ontofora_factory/stages.py
    src/ontofora_factory/judge.py --> src/ontofora_factory/tickets/handoff.py
    src/ontofora_factory/judge.py --> src/ontofora_factory/workspace.py
    src/ontofora_factory/settings.py --> src/ontofora_factory/refusal.py
    src/ontofora_factory/tickets/__init__.py --> src/ontofora_factory/stages.py
    src/ontofora_factory/tickets/files.py --> src/ontofora_factory/git/commands.py
    src/ontofora_factory/tickets/files.py --> src/ontofora_factory/refusal.py
    src/ontofora_factory/tickets/files.py --> src/ontofora_factory/stages.py
    src/ontofora_factory/tickets/files.py --> src/ontofora_factory/tickets/__init__.py
    src/ontofora_factory/tickets/files.py --> src/ontofora_factory/tickets/frontmatter.py
    src/ontofora_factory/tickets/handoff.py --> src/ontofora_factory/stages.py
    src/ontofora_factory/tickets/handoff.py --> src/ontofora_factory/text.py
    src/ontofora_factory/tickets/handoff.py --> src/ontofora_factory/tickets/frontmatter.py
    src/ontofora_factory/work.py --> src/ontofora_factory/agents/lead.py
    src/ontofora_factory/work.py --> src/ontofora_factory/git/pull_requests.py
    src/ontofora_factory/work.py --> src/ontofora_factory/git/repository.py
    src/ontofora_factory/work.py --> src/ontofora_factory/judge.py
    src/ontofora_factory/work.py --> src/ontofora_factory/process.py
    src/ontofora_factory/work.py --> src/ontofora_factory/refusal.py
    src/ontofora_factory/work.py --> src/ontofora_factory/settings.py
    src/ontofora_factory/work.py --> src/ontofora_factory/stages.py
    src/ontofora_factory/work.py --> src/ontofora_factory/text.py
    src/ontofora_factory/work.py --> src/ontofora_factory/tickets/__init__.py
    src/ontofora_factory/work.py --> src/ontofora_factory/tickets/handoff.py
    src/ontofora_factory/work.py --> src/ontofora_factory/workspace.py
    src/ontofora_factory/workspace.py --> src/ontofora_factory/text.py
```
