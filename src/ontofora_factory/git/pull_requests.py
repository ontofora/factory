"""The pull requests of a repository on GitHub, with the `gh` login of whoever started factory."""

import json
from dataclasses import dataclass
from typing import Protocol, override

from ontofora_factory.git.commands import gh

_NO_BODY = "The session left no text for this."


@dataclass(frozen=True)
class PullRequest:
    """An open pull request."""

    url: str
    body: str


class PullRequests(Protocol):
    """The pull requests of one repository."""

    def find(self, branch: str) -> PullRequest | None:
        """Find the open pull request of a branch, if there is one.

        Raises:
            OSError: There is no connection or login.
        """
        ...

    def open_or_update(self, branch: str, title: str, body: str) -> str:
        """Open a draft, or replace the body of the pull request that is open. Returns its URL.

        With an empty body, an open pull request keeps the one that it has.

        Raises:
            OSError: It was refused, or there is no connection or login.
        """
        ...


@dataclass(frozen=True)
class GitHubPullRequests(PullRequests):
    """The pull requests of one repository on GitHub."""

    repository: str
    """Its `owner/name`."""

    @override
    def find(self, branch: str) -> PullRequest | None:
        """Ask `gh` for it, and leave out those from forks."""
        fields = ("--json", "url,body,isCrossRepository")
        listed = json.loads(self._gh("list", "--state", "open", "--head", branch, *fields))
        # Anyone can open one from a fork, with a branch of the same name.
        own = [each for each in listed if not each["isCrossRepository"]]
        return PullRequest(own[0]["url"], own[0]["body"]) if own else None

    @override
    def open_or_update(self, branch: str, title: str, body: str) -> str:
        """Create or edit it with `gh`."""
        existing = self.find(branch)
        if existing and body:
            self._gh("edit", existing.url, "--body-file", "-", stdin=body)
        if existing:
            return existing.url
        options = ("--draft", "--head", branch, "--title", title, "--body-file", "-")
        return self._gh("create", *options, stdin=body or _NO_BODY).splitlines()[-1]

    def _gh(self, command: str, *arguments: str, stdin: str = "") -> str:
        return gh("pr", command, "--repo", self.repository, *arguments, stdin=stdin)
