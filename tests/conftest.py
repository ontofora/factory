import signal
lazy from collections.abc import Generator
lazy from pathlib import Path

import logfire
import pytest
from bench import TICKET, Bench

from ontofora_factory.git.commands import git

_TIMEOUT_SECONDS = 30


@pytest.fixture(autouse=True)
def _no_test_hangs() -> Generator[None]:
    """Fail a test that takes too long. A mutant can make one wait forever, unseen by mutmut."""

    def fail(*_: object) -> None:
        pytest.fail(f"no end after {_TIMEOUT_SECONDS} seconds")

    before = signal.signal(signal.SIGALRM, fail)
    signal.alarm(_TIMEOUT_SECONDS)
    yield
    signal.alarm(0)
    signal.signal(signal.SIGALRM, before)


@pytest.fixture
def bench(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Bench:
    """A project whose checks want `fee.txt` to be lower case, with ticket 7 at `build`."""
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Ada")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "ada@example.com")
    # Whatever git a person has set up, such as to sign commits, stays out of it.
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    logfire.configure(send_to_logfire=False)  # A failing test then shows what happened.
    bench = Bench(tmp_path)
    (tmp_path / "state").mkdir()
    bench.programs.mkdir()
    (bench.programs / "mise").write_text("#!/bin/sh\n")
    (bench.programs / "mise").chmod(0o755)
    git(tmp_path, "init", "--quiet", "--bare", "--initial-branch=main", str(bench.origin))
    git(tmp_path, "clone", "--quiet", str(bench.origin), str(bench.clone))
    (bench.clone / "justfile").write_text("setup:\nci:\n    ! grep '[A-Z]' fee.txt\n")
    (bench.clone / "fee.txt").write_text("paid\n")
    (bench.clone / "docs/qms").mkdir(parents=True)
    (bench.clone / "docs/qms/old.md").write_text("Agreed.\n")
    git(bench.clone, "switch", "-q", "-c", "main")
    git(bench.clone, "add", ".")
    git(bench.clone, "commit", "-qm", "feat: start")
    git(bench.clone, "push", "-q", "-u", "origin", "main")
    bench.ticket.mkdir(parents=True)
    (bench.ticket / "ticket.md").write_text(TICKET)
    return bench
