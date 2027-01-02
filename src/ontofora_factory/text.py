"""Text that comes out of a workspace, made fit to show."""

import re

_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]")


def printable(text: str) -> str:
    """The text without what a terminal obeys, such as to clear itself or fill the clipboard."""
    return _CONTROL.sub("", text)
