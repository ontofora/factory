"""Where tickets are kept, behind one interface that names no tracker (`dec-work-in-tickets`)."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

lazy from ontofora_factory.stages import Stage

TICKETS_FOLDER = ".local/tickets"
"""Where a session finds the files of tickets, from the root of the repository."""


class Turn(StrEnum):
    """Whose turn it is, as a label of the ticket (`spec-ticket`)."""

    FACTORY = "factory:running"
    PERSON = "factory:waiting"


@dataclass(frozen=True)
class Ticket:
    """What factory itself needs to know of a ticket. An agent reads the rest in its thread."""

    number: int
    name: str
    """Its number and a few words, such as `7-late-fee`. A new branch gets the same name."""
    title: str
    stage: Stage | None
    """The stage that it is in, or comes to next, if someone said so."""


class Tickets(Protocol):
    """The tickets of one repository."""

    def read(self, number: int) -> Ticket:
        """Read a ticket.

        Raises:
            RefusedError: There is no such ticket, or it cannot be read.
        """
        ...

    def files(self, number: int) -> dict[str, bytes]:
        """The ticket, its parent and what blocks it, as the files of `spec-local-tickets`.

        By their path in `TICKETS_FOLDER`.

        Raises:
            RefusedError: As for `read`.
        """
        ...

    def mark(self, number: int, turn: Turn, stage: Stage | None) -> None:
        """Say whose turn it is, and which stage runs or comes next, in place of what was said.

        Raises:
            RefusedError: As for `read`.
        """
        ...

    def comment(self, number: int, text: str) -> None:
        """Add a comment of factory's, which may open with frontmatter.

        Raises:
            RefusedError: As for `read`.
        """
        ...
