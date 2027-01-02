"""The stages of a ticket, and what factory lets each of them do (`spec-stages`)."""

from dataclasses import dataclass
from enum import StrEnum
from pathlib import PurePath
from typing import Literal


class Stage(StrEnum):
    """A kind of work on a ticket, in the order in which the names of their skills count."""

    EXPLORE = "explore"  # noqa: V107 - tickets and handoffs name it.
    DEFINE = "define"  # noqa: V107 - the same.
    DESIGN = "design"
    BUILD = "build"
    REVIEW = "review"

    @property
    def skill(self) -> str:
        """The name of the skill that says how the work is done, such as `stage-3-build`."""
        return f"stage-{list(Stage).index(self)}-{self}"


MERGE = "merge"
type Next = Stage | Literal["merge"]
"""What comes after a session. A merge is no stage: only a person does it, and the ticket ends."""


@dataclass(frozen=True)
class Rights:
    """What a session may reach and change."""

    web: bool
    """Whether it has a worker that searches and reads the web."""
    protected: tuple[str, ...]
    """What it may not change, as paths from the root of the repository. Of a folder, all in it."""

    def forbidden(self, files: list[str]) -> list[str]:
        """Those of the files that it may not change.

        Also one that takes the place of a folder on the way to a protected path, such as a link.
        """
        return [file for file in files if any(_overlap(file, path) for path in self.protected)]


def _overlap(one: str, other: str) -> bool:
    return PurePath(one).is_relative_to(other) or PurePath(other).is_relative_to(one)


_ALWAYS_PROTECTED = (
    ".github/workflows",  # GitHub runs these once they are pushed, before a person looks at them.
    ".local/tickets",  # In a person's clone, git would replace their tickets with these.
)

# A stage that is not here is done by hand, with its skill, until factory can run it.
RUNNABLE = {
    Stage.DESIGN: Rights(web=True, protected=_ALWAYS_PROTECTED),
    Stage.BUILD: Rights(web=False, protected=(*_ALWAYS_PROTECTED, "docs/qms", "docs/glossary.md")),
}
