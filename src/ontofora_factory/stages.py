"""The stages of a ticket, and what a session may do in each that factory can run."""

from dataclasses import dataclass
from enum import StrEnum
from pathlib import PurePath


class Stage(StrEnum):
    """A kind of work on a ticket."""

    EXPLORE = "explore"  # noqa: V107 - tickets and handoffs name it.
    DEFINE = "define"  # noqa: V107 - the same.
    DESIGN = "design"
    BUILD = "build"
    REVIEW = "review"


@dataclass(frozen=True)
class Rights:
    """What one stage may do, as far as factory can hold a session to it (`spec-stages`)."""

    skill: str
    web: bool
    """Whether a worker can search and read it."""
    frozen: tuple[str, ...] = ()
    """The files that it may not change, as patterns from the root of the repository."""
    checked: bool = False
    """Whether the project's checks have to pass before a review."""

    @property
    def changes(self) -> str:
        """What it may change, in words."""
        frozen = " and ".join(f"`{pattern}`" for pattern in self.frozen)
        return f"anything but {frozen}" if frozen else "any file"

    def forbidden(self, changed: list[str]) -> list[str]:
        """Those of the changed files that the stage may not change."""
        return [
            path
            for path in changed
            if any(PurePath(path).full_match(pattern) for pattern in self.frozen)
        ]


# A stage that is not here is done by hand, with its skill, until factory can run it.
RIGHTS = {
    Stage.DESIGN: Rights(skill="stage-2-design", web=True),
    Stage.BUILD: Rights(
        skill="stage-3-build",
        web=False,
        frozen=("docs/qms/**", "docs/glossary.md"),
        checked=True,
    ),
}
