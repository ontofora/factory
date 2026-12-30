"""Where tickets are kept, behind one interface that names no tracker (`dec-work-in-tickets`)."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

lazy from ontofora_factory.stages import Stage

THREAD = ".local/tickets"
"""Where a session finds its thread in the workspace, from the root of the repository."""


class State(StrEnum):
    """Whose turn it is, as a label of the ticket (`spec-ticket`)."""

    RUNNING = "factory:running"
    WAITING = "factory:waiting"


@dataclass(frozen=True)
class Ticket:
    """What factory itself needs to know of a ticket. An agent reads the rest in its thread."""

    number: int
    name: str
    """Its number and a few words, such as `7-late-fee`: also the name of its branch."""
    title: str
    stage: Stage | None
    """The stage that comes next, if someone said so."""


class Tickets(Protocol):
    """The tickets of one repository."""

    def read(self, number: int) -> Ticket:
        """The ticket.

        Raises:
            RefusedError: There is no such ticket, or it cannot be read.
        """
        ...

    def thread(self, number: int) -> dict[str, bytes]:
        """The ticket, its parent and what blocks it, as the files of `spec-local-tickets`.

        By their path from `THREAD`.
        """
        ...

    def mark(self, number: int, state: State, stage: Stage | None) -> None:
        """Say whose turn it is and which stage runs or comes next, in place of what was said."""
        ...

    def comment(self, number: int, text: str) -> None:
        """Add a comment of factory's, which may open with frontmatter."""
        ...
