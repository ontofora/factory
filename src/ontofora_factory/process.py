"""How factory runs as a process: one at a time where it has to, and stopped in good order."""

import asyncio
import fcntl
import signal
from contextlib import contextmanager
lazy from collections.abc import Awaitable, Generator
lazy from pathlib import Path

import logfire

_STOPS = (signal.SIGINT, signal.SIGTERM, signal.SIGHUP)  # The last is a closed terminal.


@contextmanager
def locked(file: Path, *, wait: bool) -> Generator[None]:
    """Hold a lock on the host. It ends with the process, so a crash leaves none.

    Raises:
        BlockingIOError: Another process has it, and we do not wait.
    """
    file.parent.mkdir(parents=True, exist_ok=True)
    with file.open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX if wait else fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


async def stoppable[T](work: Awaitable[T]) -> T:
    """Do it, and cancel it at the first Ctrl-C only: a second would stop the tidying up."""
    loop = asyncio.get_running_loop()
    task = asyncio.current_task()
    stopping = False

    def stop() -> None:
        nonlocal stopping
        if task and not stopping:
            stopping = True
            task.cancel()
            logfire.notice("Stopping: the commits are kept, which takes a moment")

    for one in _STOPS:
        if signal.getsignal(one) is not signal.SIG_IGN:  # As `nohup` sets it, to go on.
            loop.add_signal_handler(one, stop)
    return await work
