"""Factory's own clone of a repository, and the commits of a session on their way through it."""

import fcntl
import re
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
lazy from collections.abc import Generator

lazy from pydantic_ai.workspaces import Workspace

from ontofora_factory.git import git
from ontofora_factory.refusal import RefusedError
from ontofora_factory.workspace import run

AUTHOR = ("factory", "factory@ontofora.invalid")  # An address that can never be someone's.
_BUNDLE = "/tmp/factory.bundle"  # noqa: S108 - in the workspace, where the session is alone.
_ORIGIN = "refs/remotes/origin"
_NAMES = ("diff", "--name-only", "--no-renames")  # Else a moved file has only its new name.


def name_of(clone: Path) -> str:
    """The `owner/name` of the repository that a clone came from.

    Raises:
        RefusedError: It has no `origin`.
    """
    parts = re.split(r"[/:]", _origin(clone).rstrip("/").removesuffix(".git"))
    return "/".join(parts[-2:])


def root_of(folder: Path) -> Path:
    """The root of the clone that a folder is in.

    Raises:
        RefusedError: It is in none.
    """
    try:
        return Path(git(folder, "rev-parse", "--show-toplevel"))
    except OSError as error:
        message = f"{folder} is not in a clone of a repository"
        raise RefusedError(message) from error


@dataclass(frozen=True)
class Branch:
    """The branch of a ticket, as one session finds it and goes on with it.

    Until `push`, its commits are only in factory's clone, under a ref of the session's own. So no
    session finds what another was not allowed to leave, and none of it is lost.
    """

    clone: Path
    name: str
    main: str
    """The name of the branch that it merges into."""
    start: str
    """The commit that the session starts from: the branch with `main` merged into it."""
    ref: str

    @property
    def head(self) -> str:
        """The last commit that came out of the workspace."""
        return git(self.clone, "rev-parse", self.ref)

    async def put(self, workspace: Workspace) -> None:
        """Clone it into the empty working directory, with `origin/` as a person would find it."""
        number = self.name.split("-")[0]
        refs = f"{_ORIGIN}/{self.main}", f"--glob={_ORIGIN}/{number}-*", "--tags", self.ref
        bundle = self.clone / f"{self.ref.replace('/', '-')}.bundle"
        git(self.clone, "bundle", "create", str(bundle), *refs)
        await workspace.write_bytes(_BUNDLE, bundle.read_bytes())
        bundle.unlink()
        name, email = AUTHOR
        await run(
            workspace,
            f"""
            git init --quiet --initial-branch={self.name}
            git config user.name {name}
            git config user.email {email}
            git remote add origin "$URL"
            git fetch --quiet --tags {_BUNDLE} '{_ORIGIN}/*:{_ORIGIN}/*' {self.ref}
            git reset --quiet --hard {self.head}
            git symbolic-ref {_ORIGIN}/HEAD {_ORIGIN}/{self.main}
            rm {_BUNDLE}
            """,
            URL=_public(_origin(self.clone)),
        )

    async def take(self, workspace: Workspace) -> bool:
        """Bring new commits out of the workspace, and say whether there were any."""
        branch = f"refs/heads/{self.name}"
        head = (await run(workspace, f"git rev-parse {branch}")).strip()
        if head == self.head:
            return False
        if head == self.start:  # The agent dropped its commits, and a bundle cannot be empty.
            git(self.clone, "update-ref", self.ref, head)
            return False
        await run(workspace, f"git bundle create --quiet {_BUNDLE} {self.start}..{branch}")
        bundle = self.clone / f"{self.ref.replace('/', '-')}.bundle"
        bundle.write_bytes(await workspace.read_bytes(_BUNDLE))
        # What an agent made is not trusted: git checks each object, and takes nothing else.
        check = ("-c", "transfer.fsckObjects=true")
        try:
            commits = f"+{branch}:{self.ref}"
            git(self.clone, *check, "fetch", "--quiet", "--no-tags", str(bundle), commits)
        finally:
            bundle.unlink()
        return True

    def keeps_history(self) -> bool:
        """Whether the session only added to the commits that it started from."""
        return _contains(self.clone, self.ref, self.start)

    def changed(self) -> list[str]:
        """The files that differ from where the session started."""
        return git(self.clone, *_NAMES, "-z", self.start, self.ref).split("\0")[:-1]

    def differs(self) -> bool:
        """Whether the branch has anything that `main` has not."""
        return bool(git(self.clone, *_NAMES, f"{_ORIGIN}/{self.main}", self.ref))

    def push(self) -> None:
        """Push what is not there yet, without ever replacing a commit that is.

        Raises:
            OSError: It was refused, or there is no connection.
        """
        there = git(self.clone, "for-each-ref", "--format=%(refname)", f"{_ORIGIN}/{self.name}")
        if not _contains(self.clone, there or f"{_ORIGIN}/{self.main}", self.ref):
            commits = f"{self.ref}:refs/heads/{self.name}"
            git(self.clone, "push", "--quiet", "--no-follow-tags", "origin", commits)


@dataclass(frozen=True)
class Repository:
    """Factory's clone, which no person or agent works in."""

    folder: Path
    own: Path
    """The clone of the person who starts, which is only looked at."""

    def branch(self, number: int, name: str, session: str) -> Branch:
        """The up-to-date branch of a ticket: the one that is there, or else a new one.

        Raises:
            RefusedError: A person has to do something first.
        """
        with self._alone():
            self._fetch()
            main = git(self.folder, "symbolic-ref", "--short", f"{_ORIGIN}/HEAD")
            found = self._branches(self.folder, f"{_ORIGIN}/{number}-*")
            if len(found) > 1:
                message = f"ticket {number} has more than one branch: {', '.join(found)}"
                raise RefusedError(message)
            name = found[0] if found else name
            start = self._merged(name, main) if found else git(self.folder, "rev-parse", main)
            self._refuse_unpushed(number, start)
            ref = f"refs/sessions/{session}"
            git(self.folder, "update-ref", ref, start)
            return Branch(self.folder, name, main.removeprefix("origin/"), start, ref)

    @contextmanager
    def _alone(self) -> Generator[None]:
        """Wait until no other session, of another ticket, is changing the clone."""
        self.folder.parent.mkdir(parents=True, exist_ok=True)
        with self.folder.with_suffix(".lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield

    def _refuse_unpushed(self, number: int, start: str) -> None:
        for branch in self._branches(self.own, f"refs/heads/{number}-*"):
            commit = git(self.own, "rev-parse", f"refs/heads/{branch}")
            if not _contains(self.folder, start, commit):
                message = (
                    f"your clone has commits on `{branch}` that are not pushed: push them first"
                )
                raise RefusedError(message)

    def _fetch(self) -> None:
        origin = _origin(self.own)
        try:
            git(self.own, "init", "--quiet", "--bare", str(self.folder))
            git(self.folder, "config", "remote.origin.url", origin)
            git(self.folder, "config", "remote.origin.fetch", f"+refs/heads/*:{_ORIGIN}/*")
            git(self.folder, "fetch", "--quiet", "--prune", "--tags", "origin")
            git(self.folder, "remote", "set-head", "origin", "--auto")
        except OSError as error:
            message = f"cannot fetch {_public(origin)}: {error}"
            raise RefusedError(message) from error

    @staticmethod
    def _branches(clone: Path, pattern: str) -> list[str]:
        """The names of the branches of a ticket, but for those of `explore`: nobody merges them."""
        refs = git(clone, "for-each-ref", "--format=%(refname)", pattern).splitlines()
        names = (ref.removeprefix(f"{_ORIGIN}/").removeprefix("refs/heads/") for ref in refs)
        return [name for name in names if not re.match(r"\d+-explore-", name)]

    def _merged(self, name: str, main: str) -> str:
        """The branch as it is on `origin`, with `main` in it."""
        branch = f"origin/{name}"
        for one, other in ((branch, main), (main, branch)):
            if _contains(self.folder, one, other):
                return git(self.folder, "rev-parse", one)
        try:
            tree = git(self.folder, "merge-tree", "--write-tree", branch, main).splitlines()[0]
        except OSError as error:
            message = f"`{name}` conflicts with `{main}`: merge that into it first, and push"
            raise RefusedError(message) from error
        parents = ("-p", branch, "-p", main)
        message = f"Merge remote-tracking branch '{main}' into {name}"
        return git(self.folder, *_as_author(), "commit-tree", *parents, "-m", message, tree)


def _origin(clone: Path) -> str:
    try:
        return git(clone, "remote", "get-url", "origin")
    except OSError as error:
        message = f"{clone} has no remote `origin` to push to"
        raise RefusedError(message) from error


def _public(address: str) -> str:
    """The address without the login that a person may have put in it."""
    return re.sub(r"^(https?://)[^/@]*@", r"\1", address)


def _as_author() -> tuple[str, ...]:
    name, email = AUTHOR
    return "-c", f"user.name={name}", "-c", f"user.email={email}"


def _contains(clone: Path, line: str, commit: str) -> bool:
    try:
        git(clone, "merge-base", "--is-ancestor", commit, line)
    except OSError:
        return False
    return True
