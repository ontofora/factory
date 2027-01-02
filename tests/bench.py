"""A project with a remote, and a factory that works on it without a small VM, a model or GitHub."""

import os
import shutil
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import mkdtemp
from typing import override
lazy from collections.abc import AsyncGenerator, Callable

from pydantic_ai.messages import ModelMessage, ModelResponse, TextPart, ToolCallPart
from pydantic_ai.models.function import AgentInfo, DeltaToolCall, DeltaToolCalls, FunctionModel
from pydantic_ai.workspaces import LocalWorkspaceBackend, Workspace

from ontofora_factory.git.pull_requests import PullRequest, PullRequests
from ontofora_factory.git.repository import Repository
from ontofora_factory.settings import Settings
from ontofora_factory.tickets.files import FileTickets
from ontofora_factory.work import Factory
lazy from ontofora_factory.git.commands import git
lazy from ontofora_factory.stages import Stage
lazy from ontofora_factory.tickets.handoff import Handoff

TICKET = """---
title: Charge no late fee on holidays
state: open # or closed
type: feature
labels: ["mine", "factory:ready", "factory:stage:build"]
---

## Wanted

No fee.
"""
DONE = "---\nnext: review\n---\n\nNo fee on holidays any more.\n"
PULL_REQUEST_FILE = ".local/tickets/7-late-fee/pull-request.md"
WORK = (
    "echo free > fee.txt && git add fee.txt && git commit -qm 'feat: no fee' "
    f"&& echo Free > {PULL_REQUEST_FILE}"
)


type Move = str | Callable[[], str]
"""What an agent does next: `$ command`, `@worker task`, or else what it answers."""


def _response(move: str) -> ModelResponse:
    if move.startswith("$ "):
        return ModelResponse([ToolCallPart("shell", {"command": move[2:]})])
    if move.startswith("@"):
        name, task = move[1:].split(" ", 1)
        return ModelResponse([ToolCallPart("delegate_task", {"agent_name": name, "task": task})])
    return ModelResponse([TextPart(move)])


class Pulls(PullRequests):
    """Pull requests that only this test sees."""

    def __init__(self) -> None:
        self.open: dict[str, PullRequest] = {}
        self.refuses = ""

    @override
    def find(self, branch: str) -> PullRequest | None:
        return self.open.get(branch)

    @override
    def open_or_update(self, branch: str, title: str, body: str) -> str:
        if self.refuses:
            raise OSError(self.refuses)
        text = body or (self.open[branch].body if branch in self.open else "No text.")
        self.open[branch] = PullRequest(url=f"https://example.com/{title}", body=text)
        return self.open[branch].url


@dataclass
class Bench:
    """One project, and all that a test wants to say or see about work on it."""

    folder: Path
    settings: Settings = field(default_factory=lambda: Settings(requests=20, minutes=5))
    pulls: Pulls = field(default_factory=Pulls)
    asked: list[str] = field(default_factory=list)
    """What the lead was asked, each time."""
    told: list[str] = field(default_factory=list)
    """The instructions of each agent, in the order in which they came to work."""
    known: str = ""
    """All that the agent that moved last had in its conversation."""
    opened: int = 0
    """How many workspaces were made."""
    is_priced: bool = False
    """Whether the price of the model is known. Its answers then cost next to nothing."""

    @property
    def clone(self) -> Path:
        return self.folder / "clone"

    @property
    def origin(self) -> Path:
        return self.folder / "origin.git"

    @property
    def state(self) -> Path:
        return self.folder / "state"

    @property
    def programs(self) -> Path:
        """Found first in a workspace. A `mise` that installs nothing is there, as it is slow."""
        return self.folder / "programs"

    @property
    def ticket(self) -> Path:
        return self.clone / ".local/tickets/7-late-fee"

    def pushed(self, branch: str = "7-late-fee") -> list[str]:
        """The messages of the commits that a branch has on the remote, beyond `main`."""
        return git(self.origin, "log", "--format=%s", f"main..{branch}").splitlines()

    def publish(self, message: str) -> None:
        """Commit all that changed in the person's clone but the tickets, and push it."""
        git(self.clone, "add", ".", ":!.local")
        git(self.clone, "commit", "-qm", message)
        git(self.clone, "push", "-q")

    @property
    def _workspace_environment(self) -> dict[str, str]:
        """Leaves out a person's git configuration: agents would sign commits with their key."""
        git_configuration = {
            name: value for name, value in os.environ.items() if name.startswith("GIT_CONFIG_")
        }
        return {"PATH": f"{self.programs}:{os.environ['PATH']}", **git_configuration}

    @asynccontextmanager
    async def open_workspace(self) -> AsyncGenerator[Workspace]:
        self.opened += 1
        folder = Path(mkdtemp(prefix="workspace-", dir=self.folder))
        try:
            yield Workspace(LocalWorkspaceBackend(folder, env=self._workspace_environment))
        finally:
            shutil.rmtree(folder)

    def factory(self, *moves: Move) -> Factory:
        """One whose lead makes these moves."""
        left = iter(moves)

        def respond(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
            if (told := info.instructions or "") not in self.told:
                self.told.append(told)
            self.known = str(messages)
            last = messages[-1].parts[-1]
            if last.part_kind == "user-prompt" and "<system>" not in str(last.content):
                self.asked.append(str(last.content))
            move = next(left)
            return _response(move if isinstance(move, str) else move())

        async def stream(
            messages: list[ModelMessage], info: AgentInfo
        ) -> AsyncGenerator[str | DeltaToolCalls]:
            for part in respond(messages, info).parts:
                if isinstance(part, ToolCallPart):
                    yield {0: DeltaToolCall(part.tool_name, part.args_as_json_str())}
                elif isinstance(part, TextPart):
                    yield part.content

        name = "claude-opus-5-6" if self.is_priced else "scripted"
        return Factory(
            settings=self.settings,
            model=FunctionModel(respond, stream_function=stream, model_name=name),
            tickets=FileTickets(self.clone),
            repository=Repository(self.state / "clone.git", self.clone),
            pull_requests=self.pulls,
            open_workspace=self.open_workspace,
            state_folder=self.state,
        )

    def start(self, *moves: Move, stage: Stage | None = None) -> Handoff:
        return self.factory(*moves).work_on(7, stage)
