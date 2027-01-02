"""Tickets as Markdown files in one clone (`spec-thread`)."""

import re
from datetime import UTC, datetime
from typing import override
lazy from pathlib import Path

from ontofora_factory.git.commands import git
from ontofora_factory.refusal import RefusedError
from ontofora_factory.stages import Stage
from ontofora_factory.tickets import TICKETS_FOLDER, Ticket, Tickets, Turn, frontmatter

_STAGE = "factory:stage:"
_READY = "factory:ready"


class FileTickets(Tickets):
    """The tickets in `.local/tickets/` of a clone."""

    def __init__(self, clone: Path) -> None:
        """Take the root of the clone, and keep git from ever adding its tickets."""
        self._folder = clone / TICKETS_FOLDER
        if self._folder.exists() and not _is_ignored(clone):
            exclude = clone / git(clone, "rev-parse", "--git-path", "info/exclude")
            exclude.parent.mkdir(exist_ok=True)
            with exclude.open("a") as file:
                file.write(f"/{TICKETS_FOLDER}/\n")

    @override
    def read(self, number: int) -> Ticket:
        """Read `ticket.md` in the folder that opens with this number."""
        folder = self._find(number)
        fields = self._fields(folder)
        stages = [
            label.removeprefix(_STAGE) for label in _labels(fields) if label.startswith(_STAGE)
        ]
        if stages and stages[0] not in Stage:
            message = f"ticket {number} is in `{stages[0]}`, which is no stage"
            raise RefusedError(message)
        return Ticket(
            number=number,
            name=folder.name,
            title=str(fields.get("title", folder.name)),
            stage=Stage(stages[0]) if stages else None,
        )

    @override
    def files(self, number: int) -> dict[str, bytes]:
        """All in its folder, and in those of its parent and what blocks it, if they are here."""
        folder = self._find(number)
        fields = self._fields(folder)
        blockers = fields.get("blocked_by") or []
        related = [fields.get("parent"), *(blockers if isinstance(blockers, list) else [blockers])]
        folders = [folder]
        for ticket in related:
            if isinstance(ticket, int):  # Else it is of another repository, as `owner/name#5`.
                folders += self._folders(ticket)
        return {
            path.relative_to(self._folder).as_posix(): path.read_bytes()
            for each in folders
            for path in sorted(each.rglob("*"))
            if path.is_file()
        }

    @override
    def mark(self, number: int, turn: Turn, stage: Stage | None) -> None:
        """Replace factory's labels, and leave all else in the file as it is."""
        file = self._find(number) / "ticket.md"
        text = file.read_text()
        kept = [
            label
            for label in _labels(self._fields(file.parent))
            if label not in {_READY, *Turn} and not label.startswith(_STAGE)
        ]
        labels = [*kept, turn.value, *([] if stage is None else [f"{_STAGE}{stage}"])]
        new = file.with_suffix(".new")  # Never half a ticket: there is no other copy.
        new.write_text(frontmatter.replace_field(text, "labels", labels))
        new.replace(file)

    @override
    def comment(self, number: int, text: str) -> None:
        """Write the next file in `comments/`."""
        folder = self._find(number) / "comments"
        folder.mkdir(exist_ok=True)
        last = max(
            (int(file.stem) for file in folder.glob("*.md") if file.stem.isdigit()), default=0
        )
        try:
            fields, body = frontmatter.split(text)
        except ValueError:
            fields, body = {}, text
        created = datetime.now(UTC).date()
        opening = {"author": "factory", "created": created, **fields}
        (folder / f"{last + 1}.md").write_text(frontmatter.join(opening, body))

    def _folders(self, number: int) -> list[Path]:
        pattern = re.compile(rf"{number}-[\w-]+", re.ASCII)  # Its branch gets this name too.
        found = self._folder.iterdir() if self._folder.is_dir() else []
        return [folder for folder in found if folder.is_dir() and pattern.fullmatch(folder.name)]

    def _find(self, number: int) -> Path:
        found = self._folders(number)
        if len(found) != 1:
            names = ", ".join(sorted(folder.name for folder in found))
            reason = (
                f"is more than one folder: {names}"
                if found
                else f"has no folder `{number}-<words>`"
            )
            message = f"ticket {number} {reason} in {self._folder}"
            raise RefusedError(message)
        return found[0]

    @staticmethod
    def _fields(folder: Path) -> dict[str, object]:
        file = folder / "ticket.md"
        try:
            return frontmatter.split(file.read_text())[0]
        except (OSError, ValueError) as error:
            message = f"cannot read {file}: {error}"
            raise RefusedError(message) from error


def _labels(fields: dict[str, object]) -> list[str]:
    labels = fields.get("labels") or []
    return [str(label) for label in (labels if isinstance(labels, list) else [labels])]


def _is_ignored(clone: Path) -> bool:
    try:
        git(clone, "check-ignore", "--quiet", TICKETS_FOLDER)
    except OSError:
        return False
    return True
