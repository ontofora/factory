"""The lead of a session, and its workers: all that factory knows of PydanticAI's agents."""

import math
import time
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
lazy from collections.abc import AsyncGenerator, Awaitable, Callable

from pydantic_ai import Agent, AgentRunError, ModelMessage, RunContext, capture_run_messages
from pydantic_ai.capabilities import AgentCapability, Hooks
from pydantic_ai.exceptions import ModelHTTPError, RunTimedOut, UsageLimitExceeded
from pydantic_ai.usage import RunUsage, UsageLimits
from pydantic_ai.workspaces import LocalWorkspaceBackend, Workspace
from pydantic_ai_harness.coder import Coder
from pydantic_ai_harness.researcher import Researcher
from pydantic_ai_harness.skills import Skills
from pydantic_ai_harness.step_persistence import FileStepStore, StepPersistence
from pydantic_ai_harness.sub_agents import SubAgent, SubAgents
from pydantic_ai_harness.wrap_up_at_limits import WrapUpAtLimits, wrapped_up_by
lazy from pydantic_ai.models import Model

lazy from ontofora_factory.stages import Rights

_OWN_SKILLS = Path(__file__).parent / "skills"
_PROJECT_SKILLS = ".agents/skills"
_HANDOFF = "handoff"
_PROMPTS = Path(__file__).parent / "prompts"
_FOR_EVERYONE = (_PROMPTS / "everyone.md").read_text()
_FOR_LEAD = (_PROMPTS / "lead.md").read_text()
_MORE = 10
"""The requests, and the minutes, that a repair may take beyond the budget."""
_WORKER_SHARE = 4
"""A worker gets this part of the budget: the lead's own limit stops it only once it is done."""


class LeadFailedError(Exception):
    """The lead cannot go on, whatever it is asked. The message says why, for a person."""


@dataclass(frozen=True)
class Assignment:
    """What a lead has to do, and within which bounds."""

    ticket: int
    folder: str
    """Where the ticket is in the workspace."""
    text: str
    """Where the lead leaves the text of the pull request, in the workspace."""
    branch: str
    rights: Rights
    main: Path
    """A copy on the host of the project's main branch, for its skills: nobody agreed to others."""
    requests: int
    """To the model, for the lead and its workers together."""
    minutes: int
    """Of work, for all of them together."""


@dataclass(frozen=True)
class Answer:
    """What the lead said last."""

    text: str
    """Empty when the budget ended before it could say anything."""
    used_up: str = ""
    """The part of the budget that ran out, if one did."""


@dataclass
class Lead:
    """The lead of one session. It keeps its memory from one question to the next."""

    brief: str
    """What to ask first: the skills of its stage and of the handoff."""
    _assignment: Assignment
    _agent: Agent[None, str]
    _workspace: Workspace
    _usage: RunUsage = field(default_factory=RunUsage)
    _messages: list[ModelMessage] = field(default_factory=list)
    _seconds: float = 0

    async def ask(self, prompt: str) -> Answer:
        """Let it work until it answers. After the first time, that is a repair: it gets a bit more.

        Raises:
            LeadFailedError: It is no use to ask again.
        """
        more = _MORE if self._messages else 0
        requests = max(self._assignment.requests, self._usage.requests) + more
        seconds = max(self._assignment.minutes * 60 - self._seconds, 0) + more * 60
        started = time.monotonic()
        with capture_run_messages() as messages:
            try:
                result = await self._agent.run(
                    prompt,
                    message_history=self._messages,
                    timeout=seconds,
                    usage=self._usage,
                    usage_limits=UsageLimits(request_limit=requests),
                    workspace=self._workspace.backend,
                )
            except (UsageLimitExceeded, RunTimedOut) as error:
                part = "minutes" if isinstance(error, RunTimedOut) else "requests"
                self._messages = list(messages)
                return Answer("", used_up=part)
            except ModelHTTPError as error:
                message = f"the model answered with error {error.status_code}: {error.message}"
                raise LeadFailedError(message) from error
            except AgentRunError as error:
                raise LeadFailedError(str(error)) from error
            finally:
                self._seconds += time.monotonic() - started
        self._messages = result.all_messages()
        limit = wrapped_up_by(result.new_messages())
        part = {None: "", "timeout": "minutes"}.get(limit, "requests")
        return Answer(result.output, used_up=part)

    @property
    def spent(self) -> tuple[int, int, float | None]:
        """The requests and minutes so far, and the dollars, those of its workers included."""
        cost = self._usage.cost
        dollars = None if cost is None else float(round(Decimal(cost), 2))
        return self._usage.requests, math.ceil(self._seconds / 60), dollars


@asynccontextmanager
async def open_lead(
    model: Model,
    workspace: Workspace,
    assignment: Assignment,
    *,
    after_tool: Callable[[], Awaitable[None]],
    record: Path,
) -> AsyncGenerator[Lead]:
    """A lead that works in a workspace by the skill of its stage, with workers to help it.

    Args:
        model: What all of them think with.
        workspace: Where their tools act. The project is there already.
        assignment: What it has to do.
        after_tool: Called after each tool call of any of them.
        record: The folder for their conversations.
    """
    brief, skills = await _skills(assignment)
    for_everyone = _FOR_EVERYONE.format(
        folder=assignment.folder, branch=assignment.branch, changes=assignment.rights.changes
    )
    for_lead = _FOR_LEAD.format(
        text=assignment.text, requests=assignment.requests, minutes=assignment.minutes
    )

    store = FileStepStore(record, max_snapshots_per_run=1)
    share = UsageLimits(request_limit=max(assignment.requests // _WORKER_SHARE, 1))

    def shared() -> list[AgentCapability[None]]:
        return [StepPersistence[None](store=store), _calling(after_tool)]

    def worker(name: str, description: str, *abilities: AgentCapability[None]) -> SubAgent[None]:
        agent = Agent[None, str](
            model, name=name, description=description, capabilities=[*abilities, *shared()]
        )
        return SubAgent(agent, usage_limits=share, contain_errors=True, keep_partial_output=True)

    def coder(told: str, workers: list[SubAgent[None]]) -> list[AgentCapability[None]]:
        return [
            Coder[None](
                autonomy="max",
                instructions=told,
                skills=False,  # It would drop its own once there are others.
                sub_agents=SubAgents(agents=workers) if workers else False,
            ),
            skills,
        ]

    workers = [
        worker("coder", "Does a part of the work in the same files", *coder(for_everyone, []))
    ]
    if assignment.rights.web:
        purpose = "Searches and reads the web, and reports with links to its sources"
        # Coder has the second of its own: with its last request, it still reports.
        abilities = Researcher[None](sub_agents=()), WrapUpAtLimits[None]()
        workers.append(worker("researcher", purpose, *abilities))
    told = f"{for_everyone}\n{for_lead}"
    agent = Agent[None, str](model, name="lead", capabilities=[*coder(told, workers), *shared()])
    async with (
        model
    ):  # Claude Code keeps running, and its cache with it, from one question to the next.
        yield Lead(brief, assignment, agent, workspace)


async def _skills(assignment: Assignment) -> tuple[str, Skills[None]]:
    """What the lead is asked first, and the skills that all can open.

    Those are the project's own, and of factory's only what the stage or `lead.md` names.
    Where both have one of the same name, the project's counts.
    """
    here = LocalWorkspaceBackend(assignment.main)
    folders = (_PROJECT_SKILLS, _OWN_SKILLS)
    catalog = await Skills[None](folders, workspace=here, duplicate_names="keep_first").load()
    found = {skill.name: skill for skill in catalog.skills}
    stage, handoff = found[assignment.rights.skill], found[_HANDOFF]
    own = {folder.name for folder in _OWN_SKILLS.iterdir() if folder.name in found}
    named = {name for name in own if f"`{name}`" in stage.body + _FOR_LEAD}
    others = Skills[None](
        folders,
        workspace=here,
        duplicate_names="keep_first",
        exclude=own - named | {_HANDOFF},  # That one is part of the question.
        read_files=True,
    )
    return f"{stage.render(f'ticket {assignment.ticket}')}\n\n{handoff.render()}", others


def _calling(after_tool: Callable[[], Awaitable[None]]) -> Hooks[None]:
    hooks = Hooks[None]()

    @hooks.on.after_tool_execute
    async def _(_ctx: RunContext[None], *, result: object, **_call: object) -> object:
        await after_tool()
        return result

    return hooks
