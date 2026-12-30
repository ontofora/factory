"""What factory's clone does beyond what a session shows."""

import asyncio
from concurrent.futures import ThreadPoolExecutor

import pytest
from bench import DONE, WORK, Bench

from ontofora_factory.git import git
from ontofora_factory.refusal import RefusedError
from ontofora_factory.repository import name_of, root_of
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
    branch = bench.factory().repository.branch(7, "7-late-fee", "7-1")
    git(branch.clone, "remote", "set-url", "origin", address)
    git(bench.clone, "remote", "set-url", "origin", address)

    async def there() -> str:
        async with bench.open_workspace() as workspace:
            await branch.put(workspace)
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
        branches = pool.map(lambda n: repository.branch(n, f"{n}-x", f"{n}-1"), numbers)

    assert {branch.name for branch in branches} == {f"{n}-x" for n in numbers}


def test_dec_people_merge__a_tag_of_an_agent_stays_in_its_workspace(bench: Bench) -> None:
    bench.start(f"$ {WORK} && git tag -am x v9.9.9", DONE)

    assert git(bench.state / "clone.git", "tag") == ""
