"""The pull requests of a repository on GitHub, with the `gh` login of whoever started factory."""

import json
import subprocess
from dataclasses import dataclass
from typing import Protocol, override


@dataclass(frozen=True)
class PullRequest:
    """One that is open."""

    url: str
    body: str


class PullRequests(Protocol):
    """The pull requests of one repository."""

    def find(self, branch: str) -> PullRequest | None:
        """The one that is open for this branch.

        Raises:
            OSError: There is no connection or login.
        """
        ...

    def write(self, branch: str, title: str, body: str) -> str:
        """Open one as a draft, or replace the text of the one that is open. Gives its address.

        Raises:
            OSError: It was refused, or there is no connection or login.
        """
        ...


@dataclass(frozen=True)
class GitHub(PullRequests):
    """Those of `owner/name` on GitHub."""

    repository: str

    @override
    def find(self, branch: str) -> PullRequest | None:
        """Look it up by the name of its branch."""
        fields = ("--json", "url,body,isCrossRepository")
        found = json.loads(self._gh("list", "--state", "open", "--head", branch, *fields))
        # Anyone can open one from a fork, with a branch of the same name.
        ours = [one for one in found if not one["isCrossRepository"]]
        return PullRequest(ours[0]["url"], ours[0]["body"]) if ours else None

    @override
    def write(self, branch: str, title: str, body: str) -> str:
        """Create or edit it."""
        there = self.find(branch)
        if there:
            self._gh("edit", there.url, "--body-file", "-", text=body)
            return there.url
        options = ("--draft", "--head", branch, "--title", title, "--body-file", "-")
        return self._gh("create", *options, text=body).splitlines()[-1]

    def _gh(self, command: str, *arguments: str, text: str = "") -> str:
        result = subprocess.run(  # noqa: S603 - no shell reads the arguments.
            ["gh", "pr", command, "--repo", self.repository, *arguments],  # noqa: S607 - as with git.
            capture_output=True,
            check=False,
            input=text,
            text=True,
            start_new_session=True,  # As with git.
        )
        if result.returncode:
            raise OSError(result.stderr.strip())
        return result.stdout.strip()
