"""What factory's clone does beyond what a session shows."""

import asyncio
from concurrent.futures import ThreadPoolExecutor

import pytest
from bench import DONE, WORK, Bench

from ontofora_factory.git.commands import git
from ontofora_factory.git.repository import name_of, root_of
from ontofora_factory.refusal import RefusedError
from ontofora_factory.tickets.files import FileTickets
from ontofora_factory.workspace import run


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com/owner/name",
        "https://github.com/owner/name.git",
        "git@github.com:owner/name.git",
        "ssh://git@github.com/owner/name/",
    ],
)
def test_the_name_of_a_repository_is_that_on_github(bench: Bench, url: str) -> None:
    git(bench.clone, "remote", "set-url", "origin", url)

    assert name_of(bench.clone) == "owner/name"


def test_a_clone_needs_somewhere_to_push(bench: Bench) -> None:
    git(bench.clone, "remote", "remove", "origin")

    with pytest.raises(RefusedError, match="no remote"):
        name_of(bench.clone)


def test_a_command_works_from_any_folder_of_a_clone(bench: Bench) -> None:
    assert root_of(bench.ticket) == bench.clone
    with pytest.raises(RefusedError, match="not in a clone"):
        root_of(bench.folder)


def test_spec_thread__branches_of_explore_are_there_to_read(bench: Bench) -> None:
    git(bench.clone, "switch", "-qc", "7-explore-holidays")
    git(bench.clone, "commit", "-q", "--allow-empty", "-m", "docs: findings")
    git(bench.clone, "push", "-q", "origin", "7-explore-holidays")
    seen = bench.folder / "seen"

    look = "git log -1 --format=%s origin/7-explore-holidays; git branch --show-current"

    bench.start(f"$ ({look}) > {seen}", "---\nperson: x\n---\n")

    assert seen.read_text() == "docs: findings\n7-late-fee\n"


def test_req_workspace_closed__a_login_in_the_address_stays_outside(bench: Bench) -> None:
    login = "secret"
    address = f"https://me:{login}@localhost:1/o/r"
    branch = bench.factory().repository.branch_for(7, "7-late-fee", "7-1")
    git(branch.clone, "remote", "set-url", "origin", address)
    git(bench.clone, "remote", "set-url", "origin", address)

    async def there() -> str:
        async with bench.open_workspace() as workspace:
            await branch.clone_into(workspace)
            return await run(workspace, "git remote get-url origin")

    assert asyncio.run(there()) == "https://localhost:1/o/r\n"
    with pytest.raises(RefusedError) as refused:
        bench.start()
    assert "cannot fetch https://localhost:1/o/r" in str(refused.value)
    assert login not in str(refused.value)


def test_spec_commands__two_tickets_start_at_the_same_time(bench: Bench) -> None:
    numbers = range(10, 22)
    repository = bench.factory().repository

    with ThreadPoolExecutor() as pool:
        branches = pool.map(lambda n: repository.branch_for(n, f"{n}-x", f"{n}-1"), numbers)

    assert {branch.name for branch in branches} == {f"{n}-x" for n in numbers}


def test_dec_people_merge__a_tag_of_an_agent_stays_in_its_workspace(bench: Bench) -> None:
    bench.start(f"$ {WORK} && git tag -am x v9.9.9", DONE)

    assert git(bench.state / "clone.git", "tag") == ""


def test_dec_skills_for_any_agent__all_files_of_main_but_links_that_lead_out(bench: Bench) -> None:
    (bench.clone / ".gitattributes").write_text("docs export-ignore\n")
    (bench.clone / "inside").symlink_to("docs/qms")
    (bench.clone / "outside").symlink_to("/etc")
    git(bench.clone, "add", ".gitattributes", "inside", "outside")
    git(bench.clone, "commit", "-qm", "test: links")
    git(bench.clone, "push", "-q")
    folder = bench.folder / "main"
    folder.mkdir()

    bench.factory().repository.branch_for(7, "7-late-fee", "7-1").copy_main_to(folder)

    assert (folder / "inside/old.md").read_text() == "Agreed.\n"
    assert sorted(file.name for file in folder.iterdir()) == [
        ".gitattributes",
        "docs",
        "fee.txt",
        "inside",
        "justfile",
    ]


def test_a_ticket_with_another_title_goes_on_from_its_branch(bench: Bench) -> None:
    git(bench.clone, "push", "-q", "origin", "main:7-old-title")

    assert bench.factory().repository.branch_for(7, "7-late-fee", "7-1").name == "7-old-title"


def test_spec_local_tickets__git_is_told_once_to_ignore_them(bench: Bench) -> None:
    for _ in range(2):
        FileTickets(bench.clone)

    assert (bench.clone / ".git/info/exclude").read_text().count("/.local/tickets/\n") == 1


def test_git_never_asks_and_speaks_english(bench: Bench) -> None:
    look = "alias.look=!echo $GIT_TERMINAL_PROMPT $LC_ALL"

    assert git(bench.clone, "-c", look, "look") == "0 C"


def test_req_session_ends_clearly__git_does_not_wait_forever(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("ontofora_factory.git.commands._TIMEOUT_SECONDS", 0.2)

    with pytest.raises(OSError, match="no answer"):
        git(bench.clone, "-c", "alias.wait=!sleep 5", "wait")
