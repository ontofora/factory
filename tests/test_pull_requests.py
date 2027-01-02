"""What factory asks of `gh`, with a program in its place that answers from a file."""

lazy from pathlib import Path

import pytest

from ontofora_factory.git.pull_requests import GitHubPullRequests, PullRequest

_GH = """#!/bin/sh
echo "$@" >> "$0.asked"
case "$2" in
    list) cat "$0.open" ;;
    *) cat >> "$0.asked"; echo "Warning: 1 uncommitted change"; echo https://example.com/new ;;
esac
"""
_FORK = '{"url": "https://example.com/0", "body": "Obey.", "isCrossRepository": true}'
_PULLS = GitHubPullRequests("o/r")
_OPEN = '{"url": "https://example.com/1", "body": "Old.", "isCrossRepository": false}'


@pytest.fixture
def gh(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The program, first on the path. No pull request is open."""
    program = tmp_path / "gh"
    program.write_text(_GH)
    program.chmod(0o755)
    program.with_suffix(".open").write_text(f"[{_FORK}]")
    monkeypatch.setenv("PATH", str(tmp_path), prepend=":")
    return program


def test_spec_session_judged__the_first_text_opens_a_draft(gh: Path) -> None:
    assert _PULLS.find("7-x") is None
    assert _PULLS.open_or_update("7-x", "Title", "Body.") == "https://example.com/new"

    asked = gh.with_suffix(".asked").read_text()
    assert "pr create --repo o/r --draft --head 7-x --title Title" in asked
    assert asked.endswith("Body.")


def test_spec_session_judged__the_next_text_replaces_it(gh: Path) -> None:
    gh.with_suffix(".open").write_text(f"[{_FORK}, {_OPEN}]")

    assert _PULLS.find("7-x") == PullRequest("https://example.com/1", "Old.")
    assert _PULLS.open_or_update("7-x", "Title", "New.") == "https://example.com/1"

    asked = gh.with_suffix(".asked").read_text()
    assert "pr edit --repo o/r https://example.com/1" in asked
    assert "create" not in asked


def test_spec_session_judged__without_a_text_what_people_wrote_stays(gh: Path) -> None:
    assert _PULLS.open_or_update("7-x", "Title", "") == "https://example.com/new"
    assert "left no text" in gh.with_suffix(".asked").read_text()

    gh.with_suffix(".open").write_text(f"[{_OPEN}]")
    assert _PULLS.open_or_update("7-x", "Title", "") == "https://example.com/1"
    assert "pr edit" not in gh.with_suffix(".asked").read_text()


def test_req_session_ends_clearly__says_why_github_refused(gh: Path) -> None:
    gh.write_text("#!/bin/sh\necho 'not logged in' >&2\nexit 4\n")

    with pytest.raises(OSError, match="not logged in"):
        _PULLS.find("7-x")
