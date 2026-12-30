"""A project with a remote, and a factory that works on it without a small VM, a model or GitHub."""

import asyncio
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

from ontofora_factory.pull_requests import PullRequest, PullRequests
from ontofora_factory.repository import Repository
from ontofora_factory.settings import Settings
from ontofora_factory.tickets.files import FileTickets
from ontofora_factory.work import Factory
lazy from ontofora_factory.git import git
lazy from ontofora_factory.handoff import Handoff
lazy from ontofora_factory.stages import Stage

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
TEXT = ".local/tickets/7-late-fee/pull-request.md"
WORK = (
    f"echo free > fee.txt && git add fee.txt && git commit -qm 'feat: no fee' && echo Free > {TEXT}"
)


type Move = str | Callable[[], str]
"""What an agent does next: `$ command`, `@worker task`, or else what it answers."""


class Pulls(PullRequests):
    """Pull requests that only this test sees."""

    def __init__(self) -> None:
        self.open: dict[str, PullRequest] = {}
        self.refuses = ""

    @override
    def find(self, branch: str) -> PullRequest | None:
        return self.open.get(branch)

    @override
    def write(self, branch: str, title: str, body: str) -> str:
        if self.refuses:
            raise OSError(self.refuses)
        self.open[branch] = PullRequest(url=f"https://example.com/{title}", body=body)
        return self.open[branch].url


@dataclass
class Bench:
    """One project, and all that a test wants to say or see about work on it."""

    folder: Path
    settings: Settings = field(default_factory=lambda: Settings(requests=20, minutes=5))
    pulls: Pulls = field(default_factory=Pulls)
    asked: list[str] = field(default_factory=list)
    """What the lead was asked, each time."""
    opened: int = 0
    """How many workspaces were made."""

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
    def ticket(self) -> Path:
        return self.clone / ".local/tickets/7-late-fee"

    def pushed(self, branch: str = "7-late-fee") -> list[str]:
        """The messages of the commits that a branch has on the remote, beyond `main`."""
        return git(self.origin, "log", "--format=%s", f"main..{branch}").splitlines()

    @asynccontextmanager
    async def open_workspace(self) -> AsyncGenerator[Workspace]:
        self.opened += 1
        folder = Path(mkdtemp(prefix="workspace-", dir=self.folder))
        try:
            yield Workspace(LocalWorkspaceBackend(folder, env={"MISE_TRUSTED_CONFIG_PATHS": "/"}))
        finally:
            shutil.rmtree(folder)

    def factory(self, *moves: Move) -> Factory:
        """One whose lead makes these moves."""
        left = iter(moves)

        def respond(messages: list[ModelMessage], _info: AgentInfo) -> ModelResponse:
            last = messages[-1].parts[-1]
            if last.part_kind == "user-prompt" and "<system>" not in str(last.content):
                self.asked.append(str(last.content))
            following = next(left)
            move = following if isinstance(following, str) else following()
            if move.startswith("$ "):
                return ModelResponse([ToolCallPart("shell", {"command": move[2:]})])
            if move.startswith("@"):
                name, task = move[1:].split(" ", 1)
                call = {"agent_name": name, "task": task}
                return ModelResponse([ToolCallPart("delegate_task", call)])
            return ModelResponse([TextPart(move)])

        async def stream(
            messages: list[ModelMessage], info: AgentInfo
        ) -> AsyncGenerator[str | DeltaToolCalls]:
            for part in respond(messages, info).parts:
                if isinstance(part, ToolCallPart):
                    yield {0: DeltaToolCall(part.tool_name, part.args_as_json_str())}
                elif isinstance(part, TextPart):
                    yield part.content

        return Factory(
            settings=self.settings,
            model=FunctionModel(respond, stream_function=stream),
            tickets=FileTickets(self.clone),
            repository=Repository(self.state / "clone.git", self.clone),
            pull_requests=self.pulls,
            open_workspace=self.open_workspace,
            state=self.state,
        )

    def start(self, *moves: Move, stage: Stage | None = None) -> tuple[Handoff, bool]:
        return asyncio.run(self.factory(*moves).start(7, stage))
