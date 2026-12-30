"""Runs git on the host, for factory's own clone and the one of the person who starts it."""

import os
import subprocess
lazy from pathlib import Path


def git(clone: Path, *arguments: str) -> str:
    """What git printed. It never asks for a login: that is there already, or the command fails.

    Raises:
        OSError: It failed. The message is what git said.
    """
    result = subprocess.run(  # noqa: S603 - no shell reads the arguments.
        ["git", "-C", str(clone), *arguments],  # noqa: S607 - whichever git the person uses.
        capture_output=True,
        check=False,
        text=True,
        errors="backslashreplace",  # The name of a file can be any bytes.
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"},
        stdin=subprocess.DEVNULL,
        # Without the terminal, ssh cannot ask on it, and Ctrl-C is for factory only: that then
        # still needs git to keep the commits.
        start_new_session=True,
    )
    if result.returncode:
        raise OSError(result.stderr.strip() or f"git {arguments[0]} failed")
    return result.stdout.strip()
