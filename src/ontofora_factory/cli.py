"""The `factory` command: puts together what a command needs, and prints what comes of it."""

import asyncio
import logging
import os
import signal
import sys
from importlib.metadata import version
from io import TextIOWrapper
from pathlib import Path
from typing import Annotated
lazy from collections.abc import Awaitable

import logfire
import pydantic_ai
import typer

from ontofora_factory.models import model_of
from ontofora_factory.pull_requests import GitHub
from ontofora_factory.refusal import RefusedError
from ontofora_factory.repository import Repository, name_of, root_of
from ontofora_factory.settings import read_settings, state_folder
from ontofora_factory.tickets.files import FileTickets
from ontofora_factory.work import Factory
from ontofora_factory.workspace import small_vm
lazy from ontofora_factory.stages import Stage

_STOPS = (signal.SIGINT, signal.SIGTERM)

app = typer.Typer(
    no_args_is_help=True,
    add_completion=False,
    rich_markup_mode=None,  # Plain text costs an agent fewer tokens.
    pretty_exceptions_enable=False,
)


def print_version(asked: bool) -> None:  # noqa: FBT001 - Typer passes it by position.
    """Print the version and stop, when asked."""
    if asked:
        typer.echo(version("ontofora-factory"))
        raise typer.Exit


@app.callback(
    help="Takes tickets through sessions of agents, up to what a person judges and merges."
)
def main(
    *,
    _version: Annotated[
        bool,
        typer.Option("--version", callback=print_version, is_eager=True, help="Print the version."),
    ] = False,
) -> None:
    """Take the options that come before a command."""


@app.command()
def start(
    ticket: Annotated[int, typer.Argument(help="Its number, in the clone that you are in.")],
    *,
    stage: Annotated[
        Stage | None, typer.Option(help="Another stage than the one the ticket is in.")
    ] = None,
    verbose: Annotated[
        bool, typer.Option("--verbose", help="Show each model request and tool call.")
    ] = False,
) -> None:
    """Work on a ticket until it is a person's turn. Exit code 1 when no lead left a handoff."""
    _show_events(verbose=verbose)
    try:
        handoff, own = asyncio.run(_stoppable(_factory().start(ticket, stage)))
    except RefusedError as error:
        typer.echo(f"factory: {error}", err=True)
        raise typer.Exit(1) from error
    typer.echo(f"\n{handoff.markdown()}", nl=False)
    raise typer.Exit(0 if own else 1)


async def _stoppable[T](work: Awaitable[T]) -> T:
    """Do it, and cancel it at the first Ctrl-C only: a second would stop the tidying up."""
    loop = asyncio.get_running_loop()
    task = asyncio.current_task()

    def stop() -> None:
        for one in _STOPS:
            loop.add_signal_handler(one, lambda: None)
        logfire.notice("Stopping: the commits are kept, which takes a moment")
        if task:
            task.cancel()

    for one in _STOPS:
        loop.add_signal_handler(one, stop)
    return await work


def _kept(match: logfire.ScrubMatch) -> object:
    """Keep factory's own lines whole. Logfire hides what looks like a secret in all others."""
    return match.value if match.path[-1] in {"message", "title", "url", "why", "error"} else None


def _factory() -> Factory:
    """What works on the repository of the current folder."""
    clone = root_of(Path())
    settings = read_settings()
    name = name_of(clone)
    state = state_folder(name)
    return Factory(
        settings=settings,
        model=model_of(settings),
        tickets=FileTickets(clone),
        repository=Repository(state / "clone.git", clone),
        pull_requests=GitHub(name),
        open_workspace=small_vm,
        state=state,
    )


def _show_events(*, verbose: bool) -> None:
    """Print each event of a session on a line. Only with a `LOGFIRE_TOKEN` do they go elsewhere."""
    if isinstance(sys.stdout, TextIOWrapper):
        sys.stdout.reconfigure(line_buffering=True)  # Also in a file or pipe, one follows it live.
    pydantic_ai.BANNER_ENABLED = False  # noqa: V101 # ty: ignore[invalid-assignment] - PydanticAI reads it.
    logfire.configure(
        send_to_logfire=bool(os.environ.get("LOGFIRE_TOKEN")),
        data_dir="/nonexistent",  # A project could have a `.logfire/`, which would send them there.
        service_name="factory",
        inspect_arguments=False,  # Else it reads our source for each line, changed or not.
        scrubbing=logfire.ScrubbingOptions(callback=_kept),
        console=logfire.ConsoleOptions(
            span_style="simple",
            include_tags=False,
            show_project_link=False,
            min_log_level="info" if verbose else "notice",
        ),
    )
    logfire.instrument_pydantic_ai()
    # It warns when Claude Code takes long to end. By then we have its last answer.
    logging.getLogger("claude_agent_sdk").setLevel(logging.ERROR)
