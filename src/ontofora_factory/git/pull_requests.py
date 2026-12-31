"""The pull requests of a repository on GitHub, with the `gh` login of whoever started factory."""

import json
from dataclasses import dataclass
from typing import Protocol, override

from ontofora_factory.git.commands import gh

_NO_TEXT = "The session left no text for this."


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

        Without a body, one that is open keeps the text that it has.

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
        if there and body:
            self._gh("edit", there.url, "--body-file", "-", text=body)
        if there:
            return there.url
        options = ("--draft", "--head", branch, "--title", title, "--body-file", "-")
        return self._gh("create", *options, text=body or _NO_TEXT).splitlines()[-1]

    def _gh(self, command: str, *arguments: str, text: str = "") -> str:
        return gh("pr", command, "--repo", self.repository, *arguments, text=text)
