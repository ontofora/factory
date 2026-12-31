"""What the work of a session has to hold to, whatever the lead says (`spec-session-judged`)."""

from collections.abc import Callable
from contextlib import AbstractAsyncContextManager
from dataclasses import dataclass, field

import logfire
from pydantic_ai.workspaces import Workspace

from ontofora_factory.stages import Stage
from ontofora_factory.workspace import run, set_up
lazy from ontofora_factory.git.repository import Branch
lazy from ontofora_factory.stages import Rights
lazy from ontofora_factory.tickets.handoff import Handoff

type OpenWorkspace = Callable[[], AbstractAsyncContextManager[Workspace]]


@dataclass
class Judge:
    """Says what is wrong with the work on a branch, for the lead to put right, or nothing."""

    branch: Branch
    rights: Rights
    text: str
    """Where the lead leaves the text of the pull request, in its workspace."""
    open_workspace: OpenWorkspace
    _passed: dict[str, bool] = field(default_factory=dict)
    """Whether the project's checks passed, for each commit that they ran on."""

    @property
    def checks(self) -> str:
        """What came of the project's checks on the last commit."""
        return {None: "not run", True: "passed", False: "failed"}[
            self._passed.get(self.branch.head)
        ]

    async def wrong(self, workspace: Workspace, handoff: Handoff) -> str:
        """The first thing that is wrong. What takes longest to find out comes last."""
        return (
            self.overstepped()
            or await self._left_behind(workspace)
            or await self._without_text(workspace)
            or await self._failed_checks(handoff)
        )

    def overstepped(self) -> str:
        """Why the commits may not leave factory's clone, if so."""
        if not self.branch.keeps_history():
            return f"The commits before {self.branch.start[:7]} were rewritten: only add to them."
        if forbidden := self.rights.forbidden(self.branch.changed()):
            names = "\n".join(f"- {path}" for path in forbidden)
            return f"These files changed, which this stage may not:\n\n{names}"
        return ""

    async def _left_behind(self, workspace: Workspace) -> str:
        on = (await run(workspace, "git branch --show-current")).strip()
        if on != self.branch.name:
            return f"You are not on the branch `{self.branch.name}`: put your commits there."
        if files := (await run(workspace, "git status --short")).rstrip():
            return f"These files are not committed:\n\n{files}"
        if (await run(workspace, "git rev-parse HEAD")).strip() != self.branch.head:
            start = self.branch.start[:7]
            return f"Factory cannot take your commits: they have to be sound, and follow {start}."
        return ""

    async def _without_text(self, workspace: Workspace) -> str:
        if self.branch.differs() and not await workspace.exists(self.text):
            return f"There is no text for the pull request in `{self.text}`."
        return ""

    async def _failed_checks(self, handoff: Handoff) -> str:
        """What the project's checks say on a clean copy, if they matter for what comes next."""
        if handoff.next != Stage.REVIEW:
            return ""
        logfire.notice("The checks run on a clean copy")
        async with self.open_workspace() as clean:
            await self.branch.put(clean)
            try:
                await set_up(clean)
                await run(clean, "just ci 2>&1")
            except OSError as error:
                self._passed[self.branch.head] = False
                logfire.notice("The checks failed")
                return f"The project's checks fail on a clean copy of your commits:\n\n{error}"
        self._passed[self.branch.head] = True
        logfire.notice("The checks passed")
        return ""
