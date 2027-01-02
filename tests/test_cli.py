"""The `factory` command, from its arguments to what it prints."""

import os
import signal
import subprocess
import sys
lazy from pathlib import Path

import pytest
from bench import DONE, WORK, Bench
from typer.testing import CliRunner

from ontofora_factory import cli
from ontofora_factory.cli import app
from ontofora_factory.git.commands import git
from ontofora_factory.settings import Settings, read_settings


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Where the host keeps its configuration, of which there is none yet."""
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))
    (tmp_path / "config/factory").mkdir(parents=True)
    return tmp_path


def test_spec_commands__a_line_for_each_step_then_the_handoff(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(cli, "_factory", lambda: bench.factory(f"$ {WORK}", DONE))

    result = CliRunner().invoke(app, ["start", "7"])

    events, handoff = result.stdout.split("\n\n", 1)
    assert result.exit_code == 0
    assert [line.split(" ", 1)[1].split(" ")[0] for line in events.splitlines()] == [
        "Ticket",
        "The",
        "Commit",
        "The",
        "The",
        "Pull",
    ]
    assert handoff.startswith("---\nnext: review\n")
    assert handoff.endswith("No fee on holidays any more.\n")


def test_spec_commands__exit_code_1_when_factory_wrote_the_handoff(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(cli, "_factory", lambda: bench.factory("No.", "No.", "No."))

    result = CliRunner().invoke(app, ["start", "7"])

    assert result.exit_code == 1
    assert "Factory wrote this" in result.stdout


def test_spec_commands__a_second_ctrl_c_changes_nothing(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    def interrupt() -> str:
        for _ in range(2):  # Also when both come at once.
            os.kill(os.getpid(), signal.SIGINT)
        return "$ sleep 10"

    def interrupted(*_: str) -> str:
        os.kill(os.getpid(), signal.SIGINT)
        return "https://example.com"

    monkeypatch.setattr(bench.pulls, "open_or_update", interrupted)
    monkeypatch.setattr(cli, "_factory", lambda: bench.factory(f"$ {WORK}", interrupt))

    result = CliRunner().invoke(app, ["start", "7"])

    assert result.stdout.count("Stopping") == 1
    assert "It was stopped." in result.stdout
    assert "factory:waiting" in (bench.ticket / "ticket.md").read_text()


def test_spec_commands__a_line_is_shown_whole(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    ticket = bench.ticket / "ticket.md"
    ticket.write_text(ticket.read_text().replace("Charge no late fee", "Reset a password"))
    monkeypatch.setattr(cli, "_factory", lambda: bench.factory(f"$ {WORK}", DONE))

    result = CliRunner().invoke(app, ["start", "7"])

    assert "Ticket 7, Reset a password on holidays: build" in result.stdout
    assert "https://example.com/Reset a password on holidays" in result.stdout


def test_spec_commands__a_ticket_that_is_not_there_is_refused(
    bench: Bench, home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(bench.clone)

    result = CliRunner().invoke(app, ["start", "8"])

    assert result.exit_code == 1
    assert result.stderr.startswith("factory: ticket 8 has no folder `8-<words>`")
    assert (home / "state/factory").stat().st_mode & 0o077 == 0
    assert git(bench.clone, "status", "--short") == ""


def test_req_workspace_closed__a_project_does_not_configure_factory(bench: Bench) -> None:
    (bench.folder / "pyproject.toml").write_text('[tool.logfire]\nmin_level = "fatal"\n')
    script = "import ontofora_factory.cli as c, logfire; c._show_events(); logfire.notice('Done')"

    command = [sys.executable, "-c", script]
    shown = subprocess.check_output(command, cwd=bench.folder)  # noqa: S603 - our own script.

    assert b"Done" in shown


def test_spec_commands__a_step_is_shown_when_it_is_done(bench: Bench) -> None:
    script = "import ontofora_factory.cli as c, logfire, os; c._show_events(); "
    script += "logfire.notice('Done'); os._exit(0)"  # It ends without writing what is held back.

    command = [sys.executable, "-c", script]
    shown = subprocess.check_output(command, cwd=bench.folder)  # noqa: S603 - our own script.

    assert b"Done" in shown


def test_the_version_is_printed() -> None:
    assert CliRunner().invoke(app, ["--version"]).stdout.strip()[0].isdigit()


def test_spec_settings__defaults_without_a_config_file(home: Path) -> None:
    assert home.exists()
    assert read_settings() == Settings()


def test_spec_settings__the_host_decides(home: Path) -> None:
    (home / "config/factory/config.toml").write_text(
        'model = "zai:glm-5.4"\ndomains = ["go.dev"]\n'
    )

    assert read_settings() == Settings(model="zai:glm-5.4", domains=("go.dev",))


@pytest.mark.parametrize("text", ["hours = 5", "minutes = 0", "minutes"])
def test_spec_settings__a_mistake_is_named(home: Path, text: str) -> None:
    (home / "config/factory/config.toml").write_text(text)

    result = CliRunner().invoke(app, ["start", "7"])

    assert result.exit_code == 1
    assert "config.toml is wrong" in result.stderr
