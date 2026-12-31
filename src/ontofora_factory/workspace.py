"""The small VM that a session works in, and what every workspace needs before that."""

import asyncio
from contextlib import asynccontextmanager
lazy from collections.abc import AsyncGenerator, Iterable

import logfire
from pydantic_ai.workspaces import Workspace, WorkspaceError
from pydantic_ai_harness.smol_sandbox import SmolSandboxBackend
from smol import ConnectOptions, Machine, MachineConfig, ResourceSpec, SmolError

_LOCAL = ConnectOptions(target="local")
_LABELS = {"made-by": "ontofora-factory"}
_IMAGE = "buildpack-deps:trixie"
_SECONDS = 1800  # What takes longer, such as a check, hangs.
_FOLDER = "/work/repository"
_HOME = "/root"
_PATHS = (
    f"{_HOME}/.local/share/mise/shims",
    f"{_HOME}/.local/bin",
    "/usr/local/sbin",
    "/usr/local/bin",
)
_ENVIRONMENT = {
    "HOME": _HOME,
    "PATH": ":".join([*_PATHS, "/usr/sbin", "/usr/bin", "/sbin", "/bin"]),
    "MISE_YES": "1",
    "MISE_TRUSTED_CONFIG_PATHS": "/",
}
# Where tools and packages come from, each with its subdomains (`dec-sessions-in-small-vms`).
_HOSTS = [
    "cloudflarestorage.com",
    "cloudfront.net",
    "crates.io",
    "debian.org",
    "docker.com",
    "docker.io",
    "github.com",
    "githubusercontent.com",
    "jdx.dev",
    "mise.run",
    "nodejs.org",
    "npmjs.org",
    "pypi.org",
    "pythonhosted.org",
    "rust-lang.org",
    "rustup.rs",
    "sigstore.dev",
]
# For a project that names no tools itself, and for git hooks, which run uv outside the project.
_TOOLS = """
curl --fail --silent --show-error --location https://mise.run | sh
mise use --quiet --global uv just
"""


@asynccontextmanager
async def small_vm(hosts: Iterable[str] = ()) -> AsyncGenerator[Workspace]:
    """A new machine of its own, with an empty folder, that is removed at the end.

    It reaches the places that tools come from and these hosts, and nothing else: not the host that
    it runs on, nor the network around it (`req-workspace-closed`).
    """
    resources = ResourceSpec(
        cpus=4, memory_mb=8192, storage_gb=30, overlay_gb=30, allow_hosts=[*_HOSTS, *hosts]
    )
    config = MachineConfig(
        image=_IMAGE, command=["sleep", "infinity"], labels=_LABELS, resources=resources
    )
    creating = asyncio.create_task(asyncio.to_thread(Machine.create, config, _LOCAL))
    try:
        machine = await asyncio.shield(creating)
    except asyncio.CancelledError:
        await asyncio.to_thread((await creating).delete)
        raise
    try:
        backend = SmolSandboxBackend(sandbox=machine, working_dir=_FOLDER, env=_ENVIRONMENT)
        workspace = Workspace(backend)
        await run(workspace, _TOOLS)
        yield workspace
    finally:
        try:
            await asyncio.to_thread(machine.delete)
        except SmolError as error:  # The work in it is out by now.
            logfire.warn(
                "The machine {id} is left behind: {error}", id=machine.id, error=str(error)
            )


async def set_up(workspace: Workspace) -> None:
    """Install the project's tools and dependencies, as its people do in a new clone.

    Raises:
        OSError: That failed.
    """
    await run(workspace, "exec 2>&1; mise install --quiet && just setup")


async def run(workspace: Workspace, script: str, **env: str) -> str:
    """What a script printed that has to work.

    Raises:
        OSError: It did not. The message is the end of what it said.
    """
    try:
        result = await workspace.run(["bash", "-euc", script], env=env, timeout=_SECONDS)
    except (SmolError, WorkspaceError) as error:  # Such as too much output, or a script that hangs.
        raise OSError(str(error)) from error
    if result.exit_code:
        raise OSError((result.stdout + result.stderr).strip()[-2000:])
    return result.stdout
