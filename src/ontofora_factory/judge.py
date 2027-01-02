"""What the work of a session has to hold to, whatever the lead says (`spec-session-judged`)."""

from dataclasses import dataclass, field
from enum import StrEnum

import logfire
lazy from pydantic_ai.workspaces import Workspace

from ontofora_factory.stages import MERGE, Stage
from ontofora_factory.workspace import OpenWorkspace, read_file, run, set_up
lazy from ontofora_factory.git.repository import Branch
lazy from ontofora_factory.stages import Rights
lazy from ontofora_factory.tickets.handoff import Handoff


class ChecksOutcome(StrEnum):
    """What came of the project's own checks, `just setup` included."""

    PASSED = "passed"
    FAILED = "failed"
    NOT_RUN = "not run"


@dataclass
class Judge:
    """Finds what is wrong with the work on a branch.

    A problem is told as a fact, for the lead and for a person who reads the handoff. `None` means
    that there is none.
    """

    branch: Branch
    rights: Rights
    pull_request_file: str
    """Where the lead leaves the text of the pull request, in its workspace."""
    open_workspace: OpenWorkspace
    _outcomes: dict[str, ChecksOutcome] = field(default_factory=dict)
    """By the commit that they ran on."""

    @property
    def checks_outcome(self) -> ChecksOutcome:
        """That of the last commit."""
        return self._outcomes.get(self.branch.head, ChecksOutcome.NOT_RUN)

    async def first_problem(self, workspace: Workspace, handoff: Handoff) -> str | None:
        """The first problem with the work in the lead's workspace, the cheapest to find first.

        When a `review` or the merge comes next, this runs the checks in a workspace of their own,
        which can take many minutes.
        """
        return (
            await self._problem_with_commits(workspace)
            or self.why_unpublishable()
            or await self._problem_with_pull_request(workspace)
            or await self._problem_with_checks(handoff)
        )

    def why_unpublishable(self) -> str | None:
        """Why the commits may not leave factory's clone."""
        if not self.branch.keeps_history():
            start = self.branch.start_commit[:7]
            return f"The commits up to {start} were there before this session, and were rewritten."
        if forbidden := self.rights.forbidden(self.branch.changed_in_session()):
            files = "\n".join(f"- {file}" for file in forbidden)
            return f"These files changed, which this stage may not:\n\n{files}"
        return None

    async def _problem_with_commits(self, workspace: Workspace) -> str | None:
        """Look for work that did not get out of the workspace."""
        try:
            current = (await run(workspace, "git branch --show-current")).strip()
            files = (await run(workspace, "git status --short")).rstrip()
        except OSError as error:
            return f"Git does not work in the workspace:\n\n{error}"
        if current != self.branch.name:
            where = f"on `{current}`" if current else "on no branch"
            return f"The work is {where}, and not on `{self.branch.name}`."
        if files:
            return f"These files were not committed:\n\n{files}"
        try:
            await self.branch.fetch_from(workspace)
        except OSError as error:
            return f"The last commits could not be taken out:\n\n{error}"
        return None

    async def _problem_with_pull_request(self, workspace: Workspace) -> str | None:
        """Look for its text, if there is anything to merge."""
        if not self.branch.differs_from_main():
            return None
        try:
            text = await read_file(workspace, self.pull_request_file)
        except OSError as error:
            return f"There is no text for the pull request in `{self.pull_request_file}`: {error}"
        return None if text.strip() else f"`{self.pull_request_file}` is empty."

    async def _problem_with_checks(self, handoff: Handoff) -> str | None:
        """Run the checks on a clean copy, if what comes next relies on them."""
        if handoff.next not in {Stage.REVIEW, MERGE}:
            return None
        logfire.notice("The checks run on a clean copy")
        async with self.open_workspace() as clean:
            await self.branch.clone_into(clean)
            try:
                await set_up(clean)
                await run(clean, "just ci 2>&1")
            except OSError as error:
                self._outcomes[self.branch.head] = ChecksOutcome.FAILED
                logfire.notice("The checks failed")
                return f"The project's checks fail on a clean copy of the commits:\n\n{error}"
        self._outcomes[self.branch.head] = ChecksOutcome.PASSED
        logfire.notice("The checks passed")
        return None
