"""One ticket through a session, from lock to handoff: the only place that knows the order."""

import asyncio
import json
from contextlib import suppress
from dataclasses import dataclass, field
from functools import cached_property
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import logfire
lazy from pydantic_ai.models import Model
lazy from pydantic_ai.workspaces import Workspace

from ontofora_factory.agents.lead import Answer, Assignment, Lead, LeadFailedError, open_lead
from ontofora_factory.judge import ChecksOutcome, Judge
from ontofora_factory.process import locked, stoppable
from ontofora_factory.refusal import RefusedError
from ontofora_factory.stages import MERGE, RUNNABLE, Stage
from ontofora_factory.text import printable
from ontofora_factory.tickets import TICKETS_FOLDER, Ticket, Tickets, Turn
from ontofora_factory.tickets.handoff import Handoff, read_handoff
from ontofora_factory.workspace import OpenWorkspace, read_file, run, set_up
lazy from ontofora_factory.git.pull_requests import PullRequests
lazy from ontofora_factory.git.repository import Branch, Repository
lazy from ontofora_factory.settings import Settings
lazy from ontofora_factory.stages import Next

_REPAIRS = 2
"""How often work goes back to the lead, before a person has to look at it."""
_LAST_SECONDS = 60
"""To take out what is left in a workspace, which may answer no more when a session fails."""


@dataclass(frozen=True)
class Factory:
    """Takes the tickets of one repository through sessions, on this host."""

    settings: Settings
    model: Model
    tickets: Tickets
    repository: Repository
    pull_requests: PullRequests
    open_workspace: OpenWorkspace
    state_folder: Path
    """Where it keeps the locks on tickets, and the records of sessions."""

    def work_on(self, number: int, stage: Stage | None = None) -> Handoff:
        """Take a ticket through one session, and return the handoff that is on it then.

        Without a stage, the session does the one that the ticket is in. Once it runs, it always
        ends in a handoff: also when it fails, or when Ctrl-C stops it.

        Raises:
            RefusedError: No session started.
        """
        try:
            with locked(self.state_folder / "locks" / str(number), wait=False):
                # Ctrl-C ends factory at once here, also while git waits for an answer.
                session = self._new_session(number, stage)
                with logfire.span(
                    "Ticket {number}, {title}: {stage}, session {session}",
                    _level="notice",
                    number=number,
                    title=session.ticket.title,
                    stage=session.stage,
                    session=session.name,
                ):
                    return asyncio.run(stoppable(session.run()))
        except BlockingIOError as error:
            message = f"a session is working on ticket {number}"
            raise RefusedError(message) from error

    def _new_session(self, number: int, stage: Stage | None) -> _Session:
        """Prepare all that a session needs on the host. Nothing on the ticket changes yet."""
        ticket = self.tickets.read(number)
        stage = stage or ticket.stage
        if stage is None:
            message = f"ticket {number} is in no stage: pick one with --stage, {_stage_choices()}"
            raise RefusedError(message)
        if stage not in RUNNABLE:
            message = f"factory cannot do `{stage}` yet, only {_stage_choices()}: do it by hand"
            raise RefusedError(message)
        name = self._new_session_name(number)
        branch = self.repository.branch_for(number, ticket.name, name)
        (self.state_folder / "sessions" / name).mkdir(parents=True)
        return _Session(self, ticket, stage, branch, name)

    def _new_session_name(self, number: int) -> str:
        folders = (self.state_folder / "sessions").glob(f"{number}-*")
        last = max((int(folder.name.split("-")[1]) for folder in folders), default=0)
        return f"{number}-{last + 1}"


@dataclass
class _Publication:
    """What a session added, and what of it got to GitHub."""

    commits: str | None = None
    checks: ChecksOutcome | None = None
    pull_request: str | None = None
    problem: str = ""
    """What is not on GitHub and why, as a section of the handoff."""
    person: str = ""
    """What a person has to do about that."""


@dataclass
class _Session:
    """One session of a ticket, from its workspace to what it leaves."""

    factory: Factory
    ticket: Ticket
    stage: Stage
    branch: Branch
    name: str
    """The number of the ticket and that of the session, such as `7-2`."""

    # What there is so far. It is kept here so that a session that fails can still leave it.
    _lead: Lead | None = None
    _handoff: Handoff | None = None
    """The last that the lead gave."""
    _limit: str | None = None
    """The part of the budget that was used up, if one was."""
    _pull_request_body: str = ""

    _fetch_lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    async def run(self) -> Handoff:
        """Work, then leave a handoff on the ticket, whatever happened."""
        self.factory.tickets.mark(self.ticket.number, Turn.FACTORY, self.stage)
        try:
            problem = await self._work()
        except asyncio.CancelledError:
            if task := asyncio.current_task():
                task.uncancel()  # The session still has to end in order.
            problem = "It was stopped."
        except LeadFailedError as error:
            problem = f"The lead failed: {error}"
        except Exception as error:  # noqa: BLE001 - no fault may leave the ticket running.
            logfire.exception("The session failed")
            problem = f"Factory failed: {error or type(error).__name__}"
        handoff = self._final_handoff(problem, self._publish(problem))
        self._hand_over(handoff)
        return handoff

    async def _work(self) -> str | None:
        """Have the lead work in a new workspace. Returns the problem that remains, if any."""
        self._write_record(None)
        with TemporaryDirectory(dir=self._record_folder) as folder:
            main_copy = Path(folder)
            self.branch.copy_main_to(main_copy)
            async with self.factory.open_workspace() as workspace:
                await self._prepare(workspace)
                logfire.notice("The workspace is ready")
                try:
                    return await self._work_and_repair(workspace, main_copy)
                except BaseException:
                    # Only after a failure. Otherwise the judge has looked, and a commit that came
                    # later would pass as judged.
                    with suppress(TimeoutError):
                        async with asyncio.timeout(_LAST_SECONDS):
                            await self._fetch_commits(workspace)
                    raise
                finally:
                    with suppress(OSError):
                        async with asyncio.timeout(_LAST_SECONDS):
                            body = await read_file(workspace, self._pull_request_file)
                            self._pull_request_body = printable(body.decode(errors="replace"))

    async def _prepare(self, workspace: Workspace) -> None:
        """Put the repository, the ticket and the project's tools in an empty workspace."""
        await self.branch.clone_into(workspace)
        ignored = f"/{TICKETS_FOLDER}/\n/.pydantic-ai-harness/\n"  # The second is Coder's own.
        await run(workspace, 'echo "$IGNORED" >> .git/info/exclude', IGNORED=ignored)
        for path, content in self.factory.tickets.files(self.ticket.number).items():
            await workspace.write_bytes(f"{TICKETS_FOLDER}/{path}", content)
        if pull_request := self.factory.pull_requests.find(self.branch.name):
            await workspace.write_bytes(self._pull_request_file, pull_request.body.encode())
        await set_up(workspace)

    async def _work_and_repair(self, workspace: Workspace, main_copy: Path) -> str | None:
        """Have the lead work, and repair `_REPAIRS` times at most. Returns what is still wrong."""
        async with open_lead(
            self.factory.model,
            workspace,
            self._assignment(main_copy),
            after_tool=lambda: self._fetch_commits(workspace),
            conversations=self._record_folder / "conversations.db",
        ) as self._lead:
            problem = await self._take_answer(await self._lead.work(), workspace)
            for _ in range(_REPAIRS):
                if problem is None:
                    break
                logfire.notice("Sent back to the lead: {why}", why=problem.splitlines()[0])
                problem = await self._take_answer(await self._lead.repair(problem), workspace)
            return problem

    def _assignment(self, main_copy: Path) -> Assignment:
        return Assignment(
            ticket=self.ticket.number,
            ticket_folder=self._ticket_folder,
            pull_request_file=self._pull_request_file,
            branch=self.branch.name,
            skill=self.stage.skill,
            rights=RUNNABLE[self.stage],
            main_copy=main_copy,
            budget=self.factory.settings,
        )

    async def _take_answer(self, answer: Answer, workspace: Workspace) -> str | None:
        """Fetch the commits, keep the handoff, and return the first problem with them, if any."""
        await self._fetch_commits(workspace)
        if answer.limit is not None:
            self._limit = answer.limit
            logfire.notice("The budget is used up: {limit}", limit=answer.limit)
        if answer.text is None:
            return f"The budget of {answer.limit} was used up before there was a handoff."
        try:
            self._handoff = read_handoff(answer.text)
        except ValueError as error:
            return f"The last answer is no handoff: {error}."
        return await self._judge.first_problem(workspace, self._handoff)

    async def _fetch_commits(self, workspace: Workspace) -> None:
        """Bring new commits out of the workspace. The judge reports those that did not come."""
        async with self._fetch_lock:  # Workers can call tools at the same time.
            with suppress(OSError):
                if await self.branch.fetch_from(workspace):
                    head = self.branch.head[:7]
                    logfire.notice("Commit {head} is out of the workspace", head=head)

    def _publish(self, problem: str | None) -> _Publication:
        """Push the commits and write the pull request, if they may leave. Never raises."""
        publication = _Publication()
        if self._lead is None:
            return publication  # Nobody worked on it.
        branch = self.branch
        is_pushed = False
        try:
            has_commits = branch.head != branch.start_commit
            if has_commits:
                publication.commits = f"{branch.start_commit[:7]}..{branch.head[:7]}"
            if has_commits or self._judge.checks_outcome != ChecksOutcome.NOT_RUN:
                publication.checks = self._judge.checks_outcome
            why = self._judge.why_unpublishable()
            if why is None:
                branch.push()
                is_pushed = True
                if branch.differs_from_main():
                    publication.pull_request = self.factory.pull_requests.open_or_update(
                        branch.name, self.ticket.title, self._pull_request_body
                    )
                    logfire.notice("Pull request: {url}", url=publication.pull_request)
        except Exception as error:  # noqa: BLE001 - the handoff still has to get on the ticket.
            why = str(error) or type(error).__name__
        if why is not None and is_pushed:
            publication.person = "see why the pull request failed"
            publication.problem = (
                "## Pull request not written\n\nThe commits are pushed, but their pull request is "
                f"not opened or updated: {why}"
            )
        elif why is not None:
            publication.person = "see why the commits were not published"
            publication.problem = (
                f"## Not published\n\n{'' if why == problem else f'{why}\n\n'}The commits are in "
                f"factory's clone:\n\n```sh\ngit fetch {branch.clone} {branch.ref}\n```"
            )
        return publication

    def _final_handoff(self, problem: str | None, publication: _Publication) -> Handoff:
        """The lead's handoff, or else one of factory's, with what factory knows and found."""
        handoff = self._handoff or Handoff(
            next=self.stage, text="Factory wrote this, as the lead left no handoff."
        )
        following = handoff.next if problem is None else self.stage
        person = handoff.person or publication.person
        if not person and problem is not None:
            person = "see what went wrong, then start it again"
        if not person and self._limit is not None and following == self.stage:
            person = f"decide whether to go on: the budget of {self._limit} was used up"
        found = problem and f"## What factory found\n\n{problem}"
        facts = {
            "next": following,
            "person": person or _how_to_go_on(self.ticket.number, self.stage, following),
            "text": "\n\n".join(filter(None, [handoff.text.strip(), found, publication.problem])),
            "stage": self.stage,
            "session": self.name,
            "commits": publication.commits,
            "checks": publication.checks,
            "pull_request": publication.pull_request,
        }
        if self._lead:
            facts |= self._lead.spent._asdict()
        return handoff.model_copy(update=facts)

    def _hand_over(self, handoff: Handoff) -> None:
        """Put the handoff on the ticket and in the record. Each is tried, also if another fails."""
        tickets, number = self.factory.tickets, self.ticket.number
        following = None if handoff.next == MERGE else Stage(handoff.next)
        for step in (
            lambda: tickets.comment(number, handoff.markdown()),
            lambda: tickets.mark(number, Turn.PERSON, following),
            lambda: self._write_record(handoff),
        ):
            try:
                step()
            except Exception as error:  # noqa: BLE001 - such as a full disk, or a ticket that is gone.
                logfire.error("Not all of the session is kept: {error}", error=str(error))

    def _write_record(self, handoff: Handoff | None) -> None:
        """Write the facts of the session: at its start, for after a crash, and at its end."""
        facts = {
            "ticket": self.ticket.number,
            "stage": self.stage,
            "branch": self.branch.name,
            "main_commit": self.branch.main_commit,  # It has the skills that the session got.
            "start_commit": self.branch.start_commit,
            "head": self.branch.head,
            "model": self.factory.settings.model,
            "factory": version("ontofora-factory"),
            "handoff": handoff and handoff.model_dump(mode="json"),
        }
        (self._record_folder / "session.json").write_text(json.dumps(facts, indent=2))

    @cached_property
    def _judge(self) -> Judge:
        return Judge(
            self.branch,
            RUNNABLE[self.stage],
            self._pull_request_file,
            self.factory.open_workspace,
        )

    @property
    def _record_folder(self) -> Path:
        return self.factory.state_folder / "sessions" / self.name

    @property
    def _ticket_folder(self) -> str:
        return f"{TICKETS_FOLDER}/{self.ticket.name}"

    @property
    def _pull_request_file(self) -> str:
        return f"{self._ticket_folder}/pull-request.md"


def _stage_choices() -> str:
    return " or ".join(f"`{stage}`" for stage in RUNNABLE)


def _how_to_go_on(number: int, stage: Stage, following: Next) -> str:
    """What a person does when the lead asks nothing of them, as no stage follows by itself yet."""
    goes_on = following in {Stage.BUILD, Stage.REVIEW, MERGE}
    agree = "agree to the design, then " if stage is Stage.DESIGN and goes_on else ""
    if following == MERGE:
        return f"{agree}judge the pull request, and merge it"
    following = Stage(following)
    if following in RUNNABLE:
        return f"{agree}start `{following}`"
    by_hand = f"do the `{following}` by hand, with `/{following.skill} {number}`"
    return f"{agree}{by_hand}, as factory cannot do that yet"
