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
from pydantic_ai.workspaces import Workspace, WorkspaceError
lazy from pydantic_ai.models import Model

from ontofora_factory.agents.lead import Answer, Assignment, Lead, LeadFailedError, open_lead
from ontofora_factory.judge import ChecksOutcome, Judge
from ontofora_factory.process import locked, stoppable
from ontofora_factory.refusal import RefusedError
from ontofora_factory.stages import RUNNABLE, Stage
from ontofora_factory.tickets import TICKETS_FOLDER, Ticket, Tickets, Turn
from ontofora_factory.tickets.handoff import Handoff, read_handoff
from ontofora_factory.workspace import OpenWorkspace, run, set_up
lazy from ontofora_factory.git.pull_requests import PullRequests
lazy from ontofora_factory.git.repository import Branch, Repository
lazy from ontofora_factory.settings import Settings

_REPAIRS = 2
"""How often work goes back to the lead, before a person has to look at it."""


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
    is_pushed: bool = False
    problem: str | None = None
    """Why the commits are not on GitHub, or their pull request is not opened or updated."""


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
        handoff = self._final_handoff(problem, self._publish())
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
                    await self._fetch_commits(workspace)
                    raise
                finally:
                    with suppress(OSError, WorkspaceError):
                        body = await workspace.read_bytes(self._pull_request_file)
                        self._pull_request_body = body.decode(errors="replace")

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
            conversations=self._record_folder / "conversations",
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
            skill=RUNNABLE[self.stage].skill,
            rights=RUNNABLE[self.stage].rights,
            main_copy=main_copy,
            requests=self.factory.settings.requests,
            minutes=self.factory.settings.minutes,
        )

    async def _take_answer(self, answer: Answer, workspace: Workspace) -> str | None:
        """Fetch the commits, keep the handoff, and return the first problem with them, if any."""
        await self._fetch_commits(workspace)
        if answer.used_up is not None:
            logfire.notice("The budget is used up: no {part} are left", part=answer.used_up)
        if answer.text is None:
            return "Your budget is used up. Commit what is worth keeping, and say what is not done."
        try:
            self._handoff = read_handoff(answer.text)
        except ValueError as error:
            return f"Your last answer is no handoff: {error}."
        if answer.used_up is not None and not self._handoff.person:
            self._handoff.person = f"decide whether to go on: its {answer.used_up} were used up"
        return await self._judge.first_problem(workspace, self._handoff)

    async def _fetch_commits(self, workspace: Workspace) -> None:
        """Bring new commits out of the workspace. The judge reports those that did not come."""
        async with self._fetch_lock:  # Workers can call tools at the same time.
            with suppress(OSError, WorkspaceError):
                if await self.branch.fetch_from(workspace):
                    head = self.branch.head[:7]
                    logfire.notice("Commit {head} is out of the workspace", head=head)

    def _publish(self) -> _Publication:
        """Push the commits and write the pull request, if they may leave. Never raises."""
        publication = _Publication()
        if self._lead is None:
            return publication  # Nobody worked on it.
        branch = self.branch
        try:
            has_commits = branch.head != branch.start_commit
            if has_commits:
                publication.commits = f"{branch.start_commit[:7]}..{branch.head[:7]}"
            if has_commits or self._judge.checks_outcome != ChecksOutcome.NOT_RUN:
                publication.checks = self._judge.checks_outcome
            publication.problem = self._judge.why_unpublishable()
            if publication.problem is None:
                branch.push()
                publication.is_pushed = True
                if branch.differs_from_main():
                    publication.pull_request = self.factory.pull_requests.open_or_update(
                        branch.name, self.ticket.title, self._pull_request_body
                    )
                    logfire.notice("Pull request: {url}", url=publication.pull_request)
        except Exception as error:  # noqa: BLE001 - the handoff still has to get on the ticket.
            publication.problem = f"Publishing failed: {error}"
        return publication

    def _final_handoff(self, problem: str | None, publication: _Publication) -> Handoff:
        """The lead's handoff, or else one of factory's, with what factory knows and found."""
        handoff = self._handoff or Handoff(
            next=self.stage,
            person="see why the session ended, then start it again",
            text="Factory wrote this, as the lead left no handoff.",
        )
        following, person, text = handoff.next, handoff.person, handoff.text.strip()
        if problem is not None:
            following = self.stage
            person = person or "see what is still wrong, then start it again"
            text += f"\n\n## What factory found\n\n{problem}"
        if publication.problem is not None and publication.is_pushed:
            person = person or "see why the pull request failed"
            text += (
                "\n\n## Pull request not written\n\nThe commits are pushed, "
                f"but their pull request is not opened or updated. {publication.problem}"
            )
        elif publication.problem is not None:
            person = person or "see why the commits were not published"
            why = "" if publication.problem == problem else f"{publication.problem}\n\n"
            text += (
                f"\n\n## Not published\n\n{why}The commits are in factory's clone:\n\n"
                f"```sh\ngit fetch {self.branch.clone} {self.branch.ref}\n```"
            )
        if following is not None and not person:
            person = _how_to_go_on(self.stage, following)
        facts = {
            "next": following,
            "person": person,
            "text": text,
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
        for step in (
            lambda: tickets.comment(number, handoff.markdown()),
            lambda: tickets.mark(number, Turn.PERSON, handoff.next),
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
        rights = RUNNABLE[self.stage].rights
        return Judge(self.branch, rights, self._pull_request_file, self.factory.open_workspace)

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


def _how_to_go_on(stage: Stage, following: Stage) -> str:
    """What a person does when the lead asks nothing of them, as no stage follows by itself yet."""
    agree = "agree to the design, then " if stage is Stage.DESIGN else ""
    if following in RUNNABLE:
        return f"{agree}start `{following}`"
    return f"{agree}do the `{following}` by hand, as factory cannot do that yet"
