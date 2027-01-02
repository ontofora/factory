"""Factory's own clone of a repository, and the commits of a session on their way through it."""

import re
import tarfile
from dataclasses import dataclass
from pathlib import Path

lazy from pydantic_ai.workspaces import Workspace

from ontofora_factory.git.commands import git
from ontofora_factory.process import locked
from ontofora_factory.refusal import RefusedError
from ontofora_factory.workspace import read_file, run

AUTHOR = ("factory", "factory@ontofora.invalid")
"""The name and address on commits. Nobody can ever have this address."""
_BUNDLE = ".git/factory.bundle"  # In the workspace, where git does not see it.
_ORIGIN = "refs/remotes/origin"
_CHANGED_FILES = ("diff", "--name-only", "--no-renames")  # Else a moved file has only its new name.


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


@dataclass
class Branch:
    """The branch of a ticket, during one session.

    Until `push`, its commits are only in factory's clone, under a ref of the session's own. So no
    session finds what another was not allowed to leave, and none of it is lost.
    """

    clone: Path
    """Factory's own."""
    name: str
    main: str
    """The name of the branch that it merges into."""
    main_commit: str
    """Where `main` is when the session starts. It does not move on during the session."""
    start_commit: str
    """What the session starts from: the branch, with `main_commit` merged into it."""
    ref: str
    """Where the session's commits are in the clone, such as `refs/sessions/7-2`."""
    head: str
    """The last commit that came out of the workspace. Until there is one, the start commit."""

    def copy_main_to(self, folder: Path) -> None:
        """Write the files of `main` into a folder on the host, but no link that leads out of it."""
        archive = folder / ".tar"
        git(self.clone, "archive", f"--output={archive}", self.main_commit)
        # At error level 0, it skips what the filter refuses.
        with tarfile.open(archive, errorlevel=0) as files:
            files.extractall(folder, filter="data")
        archive.unlink()

    async def clone_into(self, workspace: Workspace) -> None:
        """Clone the repository into an empty workspace, on this branch and with the usual `origin`.

        Raises:
            OSError: The workspace does not answer, or git failed.
        """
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
            git init --quiet --initial-branch="$BRANCH"
            git config user.name {name}
            git config user.email {email}
            git remote add origin "$URL"
            git fetch --quiet --tags {_BUNDLE} '{_ORIGIN}/*:{_ORIGIN}/*' {self.ref}
            git reset --quiet --hard {self.head}
            git symbolic-ref {_ORIGIN}/HEAD "{_ORIGIN}/$MAIN"
            rm {_BUNDLE}
            """,
            # Names from the remote can hold what a shell obeys.
            BRANCH=self.name,
            MAIN=self.main,
            URL=_public(_origin(self.clone)),
        )

    async def fetch_from(self, workspace: Workspace) -> bool:
        """Bring the branch out of a workspace. Returns whether there were new commits.

        When its commits were dropped there, `head` goes back to the start commit.

        Raises:
            OSError: There is no such branch, or git does not accept its commits.
        """
        branch = f"refs/heads/{self.name}"
        head = (await run(workspace, 'git rev-parse "$BRANCH"', BRANCH=branch)).strip()
        if head == self.head:
            return False
        if head == self.start_commit:  # A bundle cannot be empty.
            git(self.clone, "update-ref", self.ref, head)
            self.head = head
            return False
        create = f'git bundle create --quiet {_BUNDLE} "{self.start_commit}..$BRANCH"'
        await run(workspace, create, BRANCH=branch)
        bundle = self.clone / f"{self.ref.replace('/', '-')}.bundle"
        bundle.write_bytes(await read_file(workspace, _BUNDLE))
        # What an agent made is not trusted: git checks each object, and takes nothing else.
        check = ("-c", "transfer.fsckObjects=true")
        try:
            commits = f"+{branch}:{self.ref}"
            git(self.clone, *check, "fetch", "--quiet", "--no-tags", str(bundle), commits)
        finally:
            bundle.unlink()
        self.head = git(self.clone, "rev-parse", self.ref)  # The branch may have moved on since.
        return True

    def keeps_history(self) -> bool:
        """Whether the session only added to the commits that it started from."""
        return _contains(self.clone, self.ref, self.start_commit)

    def changed_in_session(self) -> list[str]:
        """The files that differ from the start commit."""
        return git(self.clone, *_CHANGED_FILES, "-z", self.start_commit, self.ref).split("\0")[:-1]

    def differs_from_main(self) -> bool:
        """Whether there is anything to merge: files that differ from the main commit."""
        return bool(git(self.clone, *_CHANGED_FILES, self.main_commit, self.ref))

    def push(self) -> None:
        """Push the new commits, if any, without ever replacing one that is on the remote.

        Raises:
            OSError: It was refused, or there is no connection.
        """
        pushed = git(self.clone, "for-each-ref", "--format=%(refname)", f"{_ORIGIN}/{self.name}")
        if not _contains(self.clone, pushed or f"{_ORIGIN}/{self.main}", self.ref):
            commits = f"{self.ref}:refs/heads/{self.name}"
            git(self.clone, "push", "--quiet", "--no-follow-tags", "origin", commits)


@dataclass(frozen=True)
class Repository:
    """A repository that factory works on, through a clone of its own."""

    clone: Path
    """Factory's own, in which no person or agent works. The first `branch_for` makes it."""
    person_clone: Path
    """That of the person who starts, which factory never changes."""

    def branch_for(self, number: int, name: str, session: str) -> Branch:
        """Prepare a ticket's branch for a session: a new one, or the remote's with `main` in it.

        Args:
            number: That of the ticket.
            name: What to call the branch, if it is new.
            session: The name of the session.

        Raises:
            RefusedError: A person has to do something first.
        """
        # No other session, of another ticket, changes the clone meanwhile.
        with locked(self.clone.with_suffix(".lock"), wait=True):
            self._fetch()
            main_ref = git(self.clone, "symbolic-ref", "--short", f"{_ORIGIN}/HEAD")
            main_commit = git(self.clone, "rev-parse", main_ref)
            found = self._branches(self.clone, f"{_ORIGIN}/{number}-*")
            if len(found) > 1:
                message = f"ticket {number} has more than one branch: {', '.join(found)}"
                raise RefusedError(message)
            name = found[0] if found else name
            start_commit = self._with_main_merged(name, main_ref) if found else main_commit
            self._refuse_unpushed_work(number, start_commit)
            ref = f"refs/sessions/{session}"
            git(self.clone, "update-ref", ref, start_commit)
            main = main_ref.removeprefix("origin/")
            return Branch(self.clone, name, main, main_commit, start_commit, ref, head=start_commit)

    def _refuse_unpushed_work(self, number: int, start_commit: str) -> None:
        """Refuse when the person has work on the ticket's branch that a session would miss."""
        for branch in self._branches(self.person_clone, f"refs/heads/{number}-*"):
            commit = git(self.person_clone, "rev-parse", f"refs/heads/{branch}")
            if not _contains(self.clone, start_commit, commit):
                message = (
                    f"your clone has commits on `{branch}` that are not pushed: push them first"
                )
                raise RefusedError(message)
            where = git(
                self.person_clone,
                "for-each-ref",
                "--format=%(worktreepath)",
                f"refs/heads/{branch}",
            )
            if where and Path(where).is_dir() and git(Path(where), "status", "--porcelain"):
                message = (
                    f"{where} has changes on `{branch}` that are not committed: "
                    "commit and push them first, or put them away"
                )
                raise RefusedError(message)

    def _fetch(self) -> None:
        origin = _origin(self.person_clone)
        try:
            git(self.person_clone, "init", "--quiet", "--bare", str(self.clone))
            git(self.clone, "config", "remote.origin.url", origin)
            git(self.clone, "config", "remote.origin.fetch", f"+refs/heads/*:{_ORIGIN}/*")
            # These would leave files out of `copy_main_to`, or change them.
            (self.clone / "info/attributes").write_text("* -export-ignore -export-subst -filter\n")
            git(self.clone, "fetch", "--quiet", "--prune", "--tags", "origin")
            git(self.clone, "remote", "set-head", "origin", "--auto")
        except OSError as error:
            message = f"cannot fetch {_public(origin)}: {error}"
            raise RefusedError(message) from error

    @staticmethod
    def _branches(clone: Path, pattern: str) -> list[str]:
        """The names of branches, but for those of `explore`, which are never merged."""
        refs = git(clone, "for-each-ref", "--format=%(refname)", pattern).splitlines()
        names = (ref.removeprefix(f"{_ORIGIN}/").removeprefix("refs/heads/") for ref in refs)
        return [name for name in names if not re.match(r"\d+-explore-", name)]

    def _with_main_merged(self, name: str, main_ref: str) -> str:
        """The commit of a branch on the remote that has all of `main`: a new merge, if need be."""
        branch = f"origin/{name}"
        for one, other in ((branch, main_ref), (main_ref, branch)):
            if _contains(self.clone, one, other):
                return git(self.clone, "rev-parse", one)
        try:
            tree = git(self.clone, "merge-tree", "--write-tree", branch, main_ref).splitlines()[0]
        except OSError as error:
            message = f"`{name}` conflicts with `{main_ref}`: merge that into it first, and push"
            raise RefusedError(message) from error
        parents = ("-p", branch, "-p", main_ref)
        message = f"Merge remote-tracking branch '{main_ref}' into {name}"
        return git(self.clone, *_as_author(), "commit-tree", *parents, "-m", message, tree)


def _origin(clone: Path) -> str:
    try:
        return git(clone, "remote", "get-url", "origin")
    except OSError as error:
        message = f"{clone} has no remote `origin` to push to"
        raise RefusedError(message) from error


def _public(url: str) -> str:
    """The URL without the login that a person may have put in it."""
    return re.sub(r"^(https?://)[^/@]*@", r"\1", url)


def _as_author() -> tuple[str, ...]:
    name, email = AUTHOR
    return "-c", f"user.name={name}", "-c", f"user.email={email}"


def _contains(clone: Path, branch: str, commit: str) -> bool:
    """Whether a commit is in a branch, or another ref or commit."""
    try:
        git(clone, "merge-base", "--is-ancestor", commit, branch)
    except OSError:
        return False
    return True
