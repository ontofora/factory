"""The `factory` command: puts together what a command needs, and prints what comes of it."""

import logging
import sys
import warnings
from functools import partial
from importlib.metadata import version
from io import TextIOWrapper
from pathlib import Path
from typing import Annotated

import typer
lazy import logfire
lazy from pydantic_ai import CostNotFoundWarning

from ontofora_factory.refusal import RefusedError
lazy from ontofora_factory.agents.models import model_of
lazy from ontofora_factory.git.pull_requests import GitHubPullRequests
lazy from ontofora_factory.git.repository import Repository, name_of, root_of
lazy from ontofora_factory.settings import read_settings, state_folder
lazy from ontofora_factory.stages import Stage
lazy from ontofora_factory.tickets.files import FileTickets
lazy from ontofora_factory.work import Factory
lazy from ontofora_factory.workspace import small_vm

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
    ticket: Annotated[int, typer.Argument(help="The number of a ticket in the current clone.")],
    *,
    stage: Annotated[
        Stage | None, typer.Option(help="The stage to do, instead of the one the ticket is in.")
    ] = None,
) -> None:
    """Work on a ticket until it is a person's turn. Exit code 1 when no lead left a handoff."""
    _show_events()
    try:
        handoff = _factory().work_on(ticket, stage)
    except RefusedError as error:
        typer.echo(f"factory: {error}", err=True)
        raise typer.Exit(1) from error
    typer.echo(f"\n{handoff.markdown()}", nl=False)
    raise typer.Exit(0 if handoff.is_from_lead else 1)


def _unscrubbed(match: logfire.ScrubMatch) -> object:
    """Keep factory's own lines whole. Logfire hides what looks like a secret in all others."""
    ours = {"message", "title", "session", "url", "why", "error"}
    return match.value if match.path[-1] in ours else None


def _factory() -> Factory:
    """Put together the factory for the repository of the current folder."""
    clone = root_of(Path())
    settings = read_settings()
    name = name_of(clone)
    state = state_folder(name)
    return Factory(
        settings=settings,
        model=model_of(settings),
        tickets=FileTickets(clone),
        repository=Repository(state / "clone.git", clone),
        pull_requests=GitHubPullRequests(name),
        open_workspace=partial(small_vm, settings.domains),
        state_folder=state,
    )


def _show_events() -> None:
    """Print each event of a session on a line. Only with a `LOGFIRE_TOKEN` do they go elsewhere."""
    if isinstance(sys.stdout, TextIOWrapper):
        sys.stdout.reconfigure(line_buffering=True)  # Also in a file or pipe, one follows it live.
    logfire.configure(
        send_to_logfire="if-token-present",
        # Else the project's `pyproject.toml` and `.logfire/` say where they go, and the token.
        config_dir="/nonexistent",
        data_dir="/nonexistent",
        service_name="factory",
        inspect_arguments=False,  # Else it reads our source for each line, changed or not.
        scrubbing=logfire.ScrubbingOptions(callback=_unscrubbed),
        console=logfire.ConsoleOptions(
            span_style="simple",
            include_tags=False,
            show_project_link=False,
            min_log_level="notice",
        ),
    )
    logfire.instrument_pydantic_ai()
    warnings.simplefilter("ignore", CostNotFoundWarning)  # The lead says it, in one line.
    # It warns when Claude Code takes long to end. By then we have its last answer.
    logging.getLogger("claude_agent_sdk").setLevel(logging.ERROR)
