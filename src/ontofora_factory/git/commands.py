"""Runs the programs of the host that factory needs: `git`, and `gh` with its user's login."""

import os
import subprocess
lazy from pathlib import Path

_SECONDS = 600  # What takes longer waits for a connection that is gone.


def git(clone: Path, *arguments: str) -> str:
    """What git printed. It never asks for a login: that is there already, or the command fails.

    Raises:
        OSError: It failed, or got no answer. The message is what git said.
    """
    return _printed("git", "-C", str(clone), *arguments)


def gh(*arguments: str, text: str = "") -> str:
    """What GitHub's command printed, which gets the text on its standard input.

    Raises:
        OSError: It failed, or got no answer. The message is what it said.
    """
    return _printed("gh", *arguments, text=text)


def _printed(program: str, *arguments: str, text: str = "") -> str:
    try:
        result = subprocess.run(  # noqa: S603 - no shell reads the arguments.
            [program, *arguments],
            capture_output=True,
            check=False,
            input=text,
            text=True,
            errors="backslashreplace",  # The name of a file can be any bytes.
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"},
            # Without the terminal, ssh cannot ask on it, and Ctrl-C is for factory only:
            # that then still needs git to keep the commits.
            start_new_session=True,
            timeout=_SECONDS,
        )
    except subprocess.TimeoutExpired as error:
        message = f"`{program}` got no answer in {_SECONDS} seconds"
        raise OSError(message) from error
    if result.returncode:
        raise OSError(result.stderr.strip() or f"{program} {' '.join(arguments[:3])} failed")
    return result.stdout.strip()
