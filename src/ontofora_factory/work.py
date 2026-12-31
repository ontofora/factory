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

from ontofora_factory.agents.session import Assignment, Lead, LeadFailedError, open_lead
from ontofora_factory.judge import Judge, OpenWorkspace
from ontofora_factory.process import locked, stoppable
from ontofora_factory.refusal import RefusedError
from ontofora_factory.stages import RIGHTS, Rights, Stage
from ontofora_factory.tickets import THREAD, State, Ticket, Tickets
from ontofora_factory.tickets.handoff import Handoff, read_handoff
from ontofora_factory.workspace import run, set_up
lazy from ontofora_factory.git.pull_requests import PullRequests
lazy from ontofora_factory.git.repository import Branch, Repository
lazy from ontofora_factory.settings import Settings

_REPAIRS = 2


@dataclass(frozen=True)
class Factory:
    """What works on the tickets of one repository, from one host."""

    settings: Settings
    model: Model
    tickets: Tickets
    repository: Repository
    pull_requests: PullRequests
    open_workspace: OpenWorkspace
    state: Path
    """The folder for its locks and records."""

    def start(self, number: int, stage: Stage | None = None) -> tuple[Handoff, bool]:
        """Do one stage of a ticket. Gives the handoff, and whether it is the lead's own.

        Raises:
            RefusedError: It did not start.
        """
        try:
            with locked(self.state / "locks" / str(number), wait=False):
                session = self._session(number, stage)
                with logfire.span(
                    "Ticket {number}, {title}: {stage}, session {session}",
                    _level="notice",
                    number=number,
                    title=session.ticket.title,
                    stage=session.stage,
                    session=session.name,
                ):
                    # Until here, Ctrl-C ends factory at once, also while git waits for an answer.
                    return asyncio.run(stoppable(session.run()))
        except BlockingIOError as error:
            message = f"a session is working on ticket {number}"
            raise RefusedError(message) from error

    def _session(self, number: int, stage: Stage | None) -> _Session:
        """The next session of a ticket, with its branch up to date. The ticket is unmarked."""
        ticket = self.tickets.read(number)
        stage = stage or ticket.stage
        if stage is None:
            message = f"ticket {number} is in no stage: pick one with --stage, {_names()}"
            raise RefusedError(message)
        if stage not in RIGHTS:
            message = f"factory cannot do `{stage}` yet, only {_names()}: do it by hand"
            raise RefusedError(message)
        name = self._next_session(number)
        branch = self.repository.branch(number, ticket.name, name)
        (self.state / "sessions" / name).mkdir(parents=True)
        return _Session(self, ticket, stage, RIGHTS[stage], branch, name)

    def _next_session(self, number: int) -> str:
        folders = (self.state / "sessions").glob(f"{number}-*")
        last = max((int(folder.name.split("-")[1]) for folder in folders), default=0)
        return f"{number}-{last + 1}"


@dataclass
class _Session:
    """One session of a ticket, from its workspace to what it leaves."""

    factory: Factory
    ticket: Ticket
    stage: Stage
    rights: Rights
    branch: Branch
    name: str
    _lead: Lead | None = None
    _handoff: Handoff | None = None
    """The last that the lead gave."""
    _pull_request_text: str = ""
    _taking: asyncio.Lock = field(default_factory=asyncio.Lock)

    @property
    def _folder(self) -> str:
        return f"{THREAD}/{self.ticket.name}"

    @property
    def _text(self) -> str:
        return f"{self._folder}/pull-request.md"

    @cached_property
    def _judge(self) -> Judge:
        return Judge(self.branch, self.rights, self._text, self.factory.open_workspace)

    async def run(self) -> tuple[Handoff, bool]:
        """Work, then leave a handoff on the ticket, whatever happened."""
        self.factory.tickets.mark(self.ticket.number, State.RUNNING, self.stage)
        try:
            wrong = await self._work()
        except asyncio.CancelledError:
            if task := asyncio.current_task():
                task.uncancel()  # It ends in order, and gives what it has.
            wrong = "It was stopped."
        except LeadFailedError as error:
            wrong = f"The lead failed: {error}"
        except Exception as error:  # noqa: BLE001 - no fault may leave the ticket running.
            logfire.exception("The session failed")
            wrong = f"Factory failed: {error or type(error).__name__}"
        handoff = self._completed(wrong)
        self._publish(handoff)
        self._leave(handoff)
        return handoff, self._handoff is not None

    async def _work(self) -> str:
        """Have the lead do it. Gives what is still wrong at the end, if anything."""
        self._record(None)
        with TemporaryDirectory(dir=self._records) as main:
            self.branch.export(Path(main))
            async with self.factory.open_workspace() as workspace:
                await self._prepare(workspace)
                logfire.notice("The workspace is ready")
                try:
                    return await self._lead_on(workspace, Path(main))
                except BaseException:
                    # Only now: after the judge has looked, a new commit would pass as judged.
                    await self._keep(workspace)
                    raise
                finally:
                    with suppress(OSError, WorkspaceError):
                        text = await workspace.read_bytes(self._text)
                        self._pull_request_text = text.decode(errors="replace")

    async def _lead_on(self, workspace: Workspace, main: Path) -> str:
        settings = self.factory.settings
        assignment = Assignment(
            ticket=self.ticket.number,
            folder=self._folder,
            text=self._text,
            branch=self.branch.name,
            rights=self.rights,
            main=main,
            requests=settings.requests,
            minutes=settings.minutes,
        )
        async with open_lead(
            self.factory.model,
            workspace,
            assignment,
            after_tool=lambda: self._keep(workspace),
            record=self._records / "conversations",
        ) as self._lead:
            return await self._ask(self._lead, workspace)

    async def _prepare(self, workspace: Workspace) -> None:
        await self.branch.put(workspace)
        ignored = f"/{THREAD}/\n/.pydantic-ai-harness/\n"  # The second is Coder's own.
        await run(workspace, 'echo "$IGNORED" >> .git/info/exclude', IGNORED=ignored)
        for path, content in self.factory.tickets.thread(self.ticket.number).items():
            await workspace.write_bytes(f"{THREAD}/{path}", content)
        if there := self.factory.pull_requests.find(self.branch.name):
            await workspace.write_bytes(self._text, there.body.encode())
        await set_up(workspace)

    async def _keep(self, workspace: Workspace) -> None:
        """Bring new commits out, so that nothing that happens to the workspace loses them."""
        async with self._taking:  # Workers can call tools at the same time.
            with suppress(OSError, WorkspaceError):  # Such as no such branch: the judge says so.
                if await self.branch.take(workspace):
                    head = self.branch.head[:7]
                    logfire.notice("Commit {head} is out of the workspace", head=head)

    async def _ask(self, lead: Lead, workspace: Workspace) -> str:
        """Ask the lead, and again with what is wrong, as often as it may repair."""
        wrong = await self._answered(lead, lead.brief, workspace)
        for _ in range(_REPAIRS):
            if not wrong:
                break
            logfire.notice("Sent back to the lead: {why}", why=wrong.splitlines()[0])
            prompt = (
                f"Factory cannot take this yet.\n\n{wrong}\n\n"
                "Put it right and commit, then give your whole handoff again."
            )
            wrong = await self._answered(lead, prompt, workspace)
        return wrong

    async def _answered(self, lead: Lead, prompt: str, workspace: Workspace) -> str:
        """Take the lead's answer to this. Gives what is wrong with that, or with the work."""
        answer = await lead.ask(prompt)
        await self._keep(workspace)
        if answer.used_up:
            logfire.notice("The budget is used up: no {part} are left", part=answer.used_up)
        if not answer.text:
            return "Your budget is used up. Commit what is worth keeping, and say what is not done."
        try:
            self._handoff = read_handoff(answer.text)
        except ValueError as error:
            return f"Your last answer is no handoff: {error}."
        if answer.used_up and not self._handoff.person:
            self._handoff.person = f"decide whether to go on: its {answer.used_up} were used up"
        return await self._judge.wrong(workspace, self._handoff)

    def _completed(self, wrong: str) -> Handoff:
        """The lead's handoff, or else one of factory's, with what factory knows better."""
        handoff = self._handoff or Handoff(
            next=self.stage,
            person="see why the session ended, then start it again",
            text="Factory wrote this, as the lead left no handoff.",
        )
        # The last three come with `_publish`, and are never what the lead says.
        facts: dict[str, object] = {"stage": self.stage, "session": self.name}
        facts |= dict.fromkeys(("commits", "checks", "pull_request"))
        if wrong:
            facts["next"] = self.stage
            facts["person"] = handoff.person or "see what is still wrong, then start it again"
            facts["text"] = f"{handoff.text.strip()}\n\n## What factory found\n\n{wrong}\n"
        elif handoff.next is not None and not handoff.person:
            facts["person"] = _to_go_on(self.stage, handoff.next)
        if self._lead:
            facts |= zip(("requests", "minutes", "cost"), self._lead.spent, strict=True)
        return handoff.model_copy(update=facts)

    def _publish(self, handoff: Handoff) -> None:
        """Push the commits, and open or update the pull request, if they may leave."""
        if self._lead is None:
            return  # Nobody worked on it.
        branch = self.branch
        try:
            if branch.head != branch.start:
                handoff.commits = f"{branch.start[:7]}..{branch.head[:7]}"
            if branch.head != branch.start or self._judge.checks != "not run":
                handoff.checks = self._judge.checks
            problem = self._judge.overstepped()
            if not problem:
                branch.push()
            if not problem and branch.differs():
                handoff.pull_request = self.factory.pull_requests.write(
                    branch.name, self.ticket.title, self._pull_request_text
                )
                logfire.notice("Pull request: {url}", url=handoff.pull_request)
        except Exception as error:  # noqa: BLE001 - the handoff still has to get on the ticket.
            problem = f"Publishing failed: {error}"
        if problem:
            why = "" if problem in handoff.text else f"{problem}\n\n"
            handoff.person = handoff.person or "see why the commits were not published"
            handoff.text = (
                f"{handoff.text.strip()}\n\n## Not published\n\n{why}"
                f"The commits are in factory's clone:\n\n"
                f"```sh\ngit fetch {branch.clone} {branch.ref}\n```\n"
            )

    def _leave(self, handoff: Handoff) -> None:
        """Put the handoff on the ticket, and the facts in the record: each, if another fails."""
        tickets, number = self.factory.tickets, self.ticket.number
        for step in (
            lambda: tickets.comment(number, handoff.markdown()),
            lambda: tickets.mark(number, State.WAITING, handoff.next),
            lambda: self._record(handoff),
        ):
            try:
                step()
            except Exception as error:  # noqa: BLE001 - such as a full disk, or a ticket that is gone.
                logfire.error("Not all of the session is kept: {error}", error=str(error))

    @property
    def _records(self) -> Path:
        return self.factory.state / "sessions" / self.name

    def _record(self, handoff: Handoff | None) -> None:
        """Keep the facts: at the start, so that a crash leaves them too, and at the end."""
        facts = {
            "ticket": self.ticket.number,
            "stage": self.stage,
            "branch": self.branch.name,
            "main": self.branch.base,  # The project's skills are as they are there.
            "start": self.branch.start,
            "head": self.branch.head,
            "model": self.factory.settings.model,
            "factory": version("ontofora-factory"),
            "handoff": handoff and handoff.model_dump(mode="json"),
        }
        (self._records / "session.json").write_text(json.dumps(facts, indent=2))


def _names() -> str:
    return " or ".join(f"`{stage}`" for stage in RIGHTS)


def _to_go_on(stage: Stage, following: Stage) -> str:
    """What a person does when the lead asks nothing of them, as no stage follows by itself yet."""
    agree = "agree to the design, then " if stage is Stage.DESIGN else ""
    if following in RIGHTS:
        return f"{agree}start `{following}`"
    return f"{agree}do the `{following}` by hand, as factory cannot do that yet"
