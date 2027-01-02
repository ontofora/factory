"""The stages of a ticket, and how factory runs those that it can (`spec-stages`)."""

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
    """What a session may reach and change."""

    web: bool
    """Whether it has a worker that searches and reads the web."""
    protected: tuple[str, ...]
    """The files that it may not change, as patterns from the root of the repository."""

    def forbidden(self, files: list[str]) -> list[str]:
        """Those of the files that it may not change."""
        return [
            file
            for file in files
            if any(PurePath(file).full_match(pattern) for pattern in self.protected)
        ]


@dataclass(frozen=True)
class RunnableStage:
    """How factory runs a stage."""

    skill: str
    """The name of the skill that says how the work is done."""
    rights: Rights


# GitHub runs these as soon as they are pushed, before a person looked at them.
_WORKFLOWS = ".github/workflows/**"

# A stage that is not here is done by hand, with its skill, until factory can run it.
RUNNABLE = {
    Stage.DESIGN: RunnableStage("stage-2-design", Rights(web=True, protected=(_WORKFLOWS,))),
    Stage.BUILD: RunnableStage(
        "stage-3-build",
        Rights(web=False, protected=(_WORKFLOWS, "docs/qms/**", "docs/glossary.md")),
    ),
}
