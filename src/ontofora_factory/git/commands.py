"""Runs the programs of the host that factory needs: `git`, and `gh` with its user's login."""

import os
import subprocess
lazy from pathlib import Path

_TIMEOUT_SECONDS = 600  # A command that takes longer waits for a connection that is gone.


def git(clone: Path, *arguments: str) -> str:
    """Run git in a clone, and return what it printed. It never asks for a login, but fails.

    Raises:
        OSError: It failed, or got no answer. The message is what git said.
    """
    return _run("git", "-C", str(clone), *arguments)


def gh(*arguments: str, stdin: str = "") -> str:
    """Run GitHub's command, and return what it printed.

    Raises:
        OSError: It failed, or got no answer. The message is what `gh` said.
    """
    return _run("gh", *arguments, stdin=stdin)


def _run(program: str, *arguments: str, stdin: str = "") -> str:
    try:
        result = subprocess.run(  # noqa: S603 - no shell reads the arguments.
            [program, *arguments],
            capture_output=True,
            check=False,
            input=stdin,
            text=True,
            errors="backslashreplace",  # The name of a file can be any bytes.
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"},
            # Without the terminal, ssh cannot ask on it, and Ctrl-C is for factory only:
            # that then still needs git to keep the commits.
            start_new_session=True,
            timeout=_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired as error:
        message = f"`{program}` got no answer in {_TIMEOUT_SECONDS} seconds"
        raise OSError(message) from error
    if result.returncode:
        raise OSError(result.stderr.strip() or f"{program} {' '.join(arguments[:3])} failed")
    return result.stdout.strip()
