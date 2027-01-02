"""What a session leaves on its ticket for whoever goes on (`spec-handoff`)."""

import re
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from ontofora_factory.tickets import frontmatter
lazy from ontofora_factory.stages import Stage

_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]")  # In a terminal, these can do anything.


class Handoff(BaseModel):
    """Who goes on, the facts of the session, and the text.

    A lead gives `next`, `person` and `text`. The rest is what factory knows.
    """

    model_config = ConfigDict(extra="ignore", coerce_numbers_to_str=True)

    next: Stage | None = None
    """The stage that comes next, or `None` when only a person has something left to do."""
    person: str = ""
    """What a person has to do first, if anything."""
    stage: Stage | None = None
    """The one that the session did."""
    commits: str | None = None
    """What the session added, as git writes a range: the commit before, `..`, and the last."""
    checks: str | None = None
    """What came of the project's checks on the last commit: `passed`, `failed` or `not run`."""
    pull_request: str | None = None
    """Its URL."""
    session: str | None = None
    requests: int | None = None
    minutes: int | None = None
    cost: float | None = None
    """In dollars."""
    text: str = Field(default="", exclude=True)
    """The Markdown after the fields."""
    is_from_lead: bool = Field(default=False, exclude=True)
    """Whether a lead gave it. Factory writes one when no lead did."""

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
    """Read the handoff in the last answer of a lead.

    Raises:
        ValueError: There is none. The message says why, for the lead.
    """
    opening = re.search(r"^---[ \t]*$", answer, re.MULTILINE)
    # Some models say a few words first, which are not for the ticket.
    fields, text = frontmatter.split(answer[opening.start() :] if opening else answer)
    try:
        return Handoff.model_validate(
            {
                "next": fields.get("next"),
                "person": fields.get("person") or "",
                "text": text,
                "is_from_lead": True,
            }
        )
    except ValidationError as error:
        problems = (
            ": ".join([*map(str, problem["loc"]), problem["msg"].removeprefix("Value error, ")])
            for problem in error.errors()
        )
        raise ValueError("; ".join(problems)) from error
