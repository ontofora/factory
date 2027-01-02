"""The lead of a session, and its workers: all that factory knows of PydanticAI's agents."""

import math
import time
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple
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

_FACTORY_SKILLS = Path(__file__).parent / "skills"
_PROJECT_SKILLS = ".agents/skills"
_HANDOFF = "handoff"
_PROMPTS = Path(__file__).parent / "prompts"
_FOR_EVERYONE = (_PROMPTS / "everyone.md").read_text()
_FOR_LEAD = (_PROMPTS / "lead.md").read_text()
_REPAIR = (_PROMPTS / "repair.md").read_text()
_REPAIR_EXTRA = 10
"""The requests, and the minutes, that a repair may take beyond the budget."""
_WORKER_SHARE = 0.25
"""The part of the requests that one worker may take. The lead's own limit cannot stop a worker."""


class LeadFailedError(Exception):
    """The lead cannot go on, whatever it is asked. The message says why, for a person."""


@dataclass(frozen=True)
class Assignment:
    """What a lead has to do, and within which bounds. Paths are those in the workspace."""

    ticket: int
    ticket_folder: str
    pull_request_file: str
    """Where the lead leaves the text of the pull request."""
    branch: str
    skill: str
    """The name of the skill that says how the work of this stage is done."""
    rights: Rights
    main_copy: Path
    """On the host: the files of the main branch. People agreed to the skills in there."""
    requests: int
    """To the model, for the lead and its workers together."""
    minutes: int
    """Of work, for all of them together."""


@dataclass(frozen=True)
class Answer:
    """What the lead said last."""

    text: str | None
    """`None` when the budget ended before it could say anything."""
    used_up: str | None = None
    """The part of the budget that ran out, if one did: `requests` or `minutes`."""


class Spent(NamedTuple):
    """What a lead and its workers used so far. A handoff has the same fields."""

    requests: int
    minutes: int
    """Rounded up."""
    cost: float | None
    """In dollars, or `None` when the price of the model is not known."""


@dataclass
class Lead:
    """The lead of one session. It remembers its work when it has to repair something."""

    _brief: str
    """What to ask first: the skills of its stage and of the handoff."""
    _assignment: Assignment
    _agent: Agent[None, str]
    _workspace: Workspace
    _usage: RunUsage = field(default_factory=RunUsage)
    _messages: list[ModelMessage] = field(default_factory=list)
    _seconds: float = 0
    """How long it worked so far."""

    async def work(self) -> Answer:
        """Do the assignment, within its budget.

        Raises:
            LeadFailedError: The model or its provider failed.
        """
        return await self._ask(self._brief)

    async def repair(self, problem: str) -> Answer:
        """Put a problem right, for which it may go a little beyond the budget.

        Raises:
            LeadFailedError: The model or its provider failed.
        """
        return await self._ask(_REPAIR.format(problem=problem), extra=_REPAIR_EXTRA)

    @property
    def spent(self) -> Spent:
        """What it used so far."""
        cost = self._usage.cost
        dollars = None if cost is None else float(round(Decimal(cost), 2))
        return Spent(self._usage.requests, math.ceil(self._seconds / 60), dollars)

    async def _ask(self, prompt: str, extra: int = 0) -> Answer:
        """Let it work until it answers, for so many requests and minutes beyond the budget."""
        requests = max(self._assignment.requests, self._usage.requests) + extra
        seconds = max(self._assignment.minutes * 60 - self._seconds, 0) + extra * 60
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
                self._messages = list(messages)
                return Answer(None, "minutes" if isinstance(error, RunTimedOut) else "requests")
            except ModelHTTPError as error:
                message = f"the model answered with error {error.status_code}: {error.message}"
                raise LeadFailedError(message) from error
            except AgentRunError as error:
                raise LeadFailedError(str(error)) from error
            finally:
                self._seconds += time.monotonic() - started
        self._messages = result.all_messages()
        limit = wrapped_up_by(result.new_messages())
        used_up = {None: None, "timeout": "minutes"}.get(limit, "requests")
        return Answer(result.output, used_up)


@asynccontextmanager
async def open_lead(
    model: Model,
    workspace: Workspace,
    assignment: Assignment,
    *,
    after_tool: Callable[[], Awaitable[None]],
    conversations: Path,
) -> AsyncGenerator[Lead]:
    """A lead for this assignment, with workers to help it.

    Args:
        model: What all of them think with.
        workspace: Where their tools act. The project is there already.
        assignment: What it has to do.
        after_tool: Called after each tool call of any of them.
        conversations: The folder where each of them leaves its conversation.
    """
    brief, skills = await _brief_and_skills(assignment)
    for_everyone = _FOR_EVERYONE.format(
        folder=assignment.ticket_folder,
        branch=assignment.branch,
        protected=", ".join(f"`{pattern}`" for pattern in assignment.rights.protected),
    )
    for_lead = _FOR_LEAD.format(
        pull_request_file=assignment.pull_request_file,
        requests=assignment.requests,
        minutes=assignment.minutes,
    )

    store = FileStepStore(conversations, max_snapshots_per_run=1)
    worker_requests = max(int(assignment.requests * _WORKER_SHARE), 1)

    def observed() -> list[AgentCapability[None]]:
        return [StepPersistence[None](store=store), _after_each_tool(after_tool)]

    def worker(name: str, description: str, *abilities: AgentCapability[None]) -> SubAgent[None]:
        agent = Agent[None, str](
            model, name=name, description=description, capabilities=[*abilities, *observed()]
        )
        return SubAgent(
            agent,
            usage_limits=UsageLimits(request_limit=worker_requests),
            contain_errors=True,
            keep_partial_output=True,
        )

    def coding(instructions: str, workers: list[SubAgent[None]]) -> list[AgentCapability[None]]:
        return [
            Coder[None](
                autonomy="max",
                instructions=instructions,
                skills=False,  # It would drop its own once there are others.
                sub_agents=SubAgents(agents=workers) if workers else False,
            ),
            *skills,
        ]

    workers = [
        worker("coder", "Does a part of the work in the same files", *coding(for_everyone, []))
    ]
    if assignment.rights.web:
        purpose = "Searches and reads the web, and reports with links to its sources"
        # Coder has the second of its own: with its last request, it still reports.
        abilities = Researcher[None](sub_agents=()), WrapUpAtLimits[None]()
        workers.append(worker("researcher", purpose, *abilities))
    abilities = coding(f"{for_everyone}\n{for_lead}", workers)
    agent = Agent[None, str](model, name="lead", capabilities=[*abilities, *observed()])
    # Open for the whole session: Claude Code then keeps running, and its cache with it.
    async with model:
        yield Lead(brief, assignment, agent, workspace)


async def _brief_and_skills(assignment: Assignment) -> tuple[str, list[Skills[None]]]:
    """What the lead is asked first, and the skills that it and its workers can open.

    Those are the project's own, and of factory's only what the stage or `lead.md` names.
    Where both have one of the same name, the project's counts.
    """
    main_copy = LocalWorkspaceBackend(assignment.main_copy)
    both = (_PROJECT_SKILLS, _FACTORY_SKILLS)
    catalog = await Skills[None](both, workspace=main_copy, duplicate_names="keep_first").load()
    by_name = {skill.name: skill for skill in catalog.skills}
    stage, handoff = by_name[assignment.skill], by_name[_HANDOFF]
    brief = f"{stage.render(f'ticket {assignment.ticket}')}\n\n{handoff.render()}"

    in_brief = {assignment.skill, _HANDOFF}
    ours = _names_in(_FACTORY_SKILLS) - _names_in(assignment.main_copy / _PROJECT_SKILLS)
    named = {name for name in ours - in_brief if f"`{name}`" in stage.body + _FOR_LEAD}
    return brief, [
        Skills[None](
            _PROJECT_SKILLS,
            workspace=main_copy,
            exclude=in_brief,
            unknown_names="skip",  # A project need not have them.
            read_files=True,
        ),
        Skills[None](_FACTORY_SKILLS, workspace=main_copy, include=named, read_files=True),
    ]


def _names_in(skills: Path) -> set[str]:
    return {file.parent.name for file in skills.glob("*/SKILL.md")}


def _after_each_tool(call: Callable[[], Awaitable[None]]) -> Hooks[None]:
    hooks = Hooks[None]()

    @hooks.on.after_tool_execute
    async def _(_ctx: RunContext[None], *, result: object, **_call: object) -> object:
        await call()
        return result

    return hooks
