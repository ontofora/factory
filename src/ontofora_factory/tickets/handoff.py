"""What a session leaves on its ticket for whoever goes on (`spec-handoff`)."""

import re
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from ontofora_factory.tickets import frontmatter
lazy from ontofora_factory.stages import Stage

_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]")  # In a terminal, these can do anything.


class Handoff(BaseModel):
    """A handoff: who is next, the facts of the session, and the text."""

    model_config = ConfigDict(extra="ignore", coerce_numbers_to_str=True)

    next: Stage | None = None
    person: str = ""
    stage: Stage | None = None
    commits: str | None = None
    checks: str | None = None
    pull_request: str | None = None
    session: str | None = None
    requests: int | None = None
    minutes: int | None = None
    cost: float | None = None
    text: str = Field(default="", exclude=True)

    @model_validator(mode="after")
    def _says_who_is_next(self) -> Self:
        if self.next is None and not self.person:
            message = "neither `next` nor `person` says who goes on"
            raise ValueError(message)
        return self

    def markdown(self) -> str:
        """The handoff as it is on the ticket."""
        text = _CONTROL.sub("", self.text)
        return frontmatter.join(self.model_dump(mode="json", exclude_defaults=True), text)


def read_handoff(answer: str) -> Handoff:
    """The handoff in the last answer of any agent.

    Raises:
        ValueError: It is not one. The message says why, for the agent that wrote it.
    """
    opening = re.search(r"^---[ \t]*$", answer, re.MULTILINE)
    # Some models say a few words first, which are not for the ticket.
    fields, text = frontmatter.split(answer[opening.start() :] if opening else answer)
    try:
        return Handoff.model_validate({**fields, "text": text})
    except ValidationError as error:
        problems = (
            ": ".join([*map(str, one["loc"]), one["msg"].removeprefix("Value error, ")])
            for one in error.errors()
        )
        raise ValueError("; ".join(problems)) from error
