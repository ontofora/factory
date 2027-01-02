"""The small VM that a session works in, and how to set up any workspace and run scripts in it."""

import asyncio
from collections.abc import AsyncGenerator, Callable, Iterable
from contextlib import AbstractAsyncContextManager, asynccontextmanager

import logfire
from pydantic_ai.workspaces import Workspace, WorkspaceError
from pydantic_ai_harness.smol_sandbox import SmolSandboxBackend
from smol import ConnectOptions, Machine, MachineConfig, ResourceSpec, SmolError

from ontofora_factory.text import printable

_LOCAL = ConnectOptions(target="local")
_LABELS = {"made-by": "ontofora-factory"}
_IMAGE = "buildpack-deps:trixie"
_TIMEOUT_SECONDS = 1800  # For one script. Checks that take longer are taken to hang.
_MOST_BYTES = 200_000_000  # Of a file that comes out, as all of it is in the host's memory.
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
_DOMAINS = [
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
_INSTALL_TOOLS = """
curl --fail --silent --show-error --location https://mise.run | sh
mise use --quiet --global uv just
"""

type OpenWorkspace = Callable[[], AbstractAsyncContextManager[Workspace]]
"""Makes a new, empty workspace, and throws it away at the end."""


@asynccontextmanager
async def small_vm(domains: Iterable[str] = ()) -> AsyncGenerator[Workspace]:
    """A workspace in a new machine of its own, which is removed at the end.

    It reaches the domains that tools come from, and those given here. All else is closed to it,
    the host and the network around that included (`req-workspace-closed`).
    """
    resources = ResourceSpec(
        cpus=4, memory_mb=8192, storage_gb=30, overlay_gb=30, allow_hosts=[*_DOMAINS, *domains]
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
        await run(workspace, _INSTALL_TOOLS)
        yield workspace
    finally:
        try:
            await asyncio.to_thread(machine.delete)
        except SmolError as error:  # The work in it is out by now.
            logfire.warn(
                "The machine {id} is left behind: {error}", id=machine.id, error=str(error)
            )


async def set_up(workspace: Workspace) -> None:
    """Install the project's tools and dependencies, as people do in a new clone.

    Raises:
        OSError: It failed.
    """
    await run(workspace, "exec 2>&1; mise install --quiet && just setup")


async def run(workspace: Workspace, script: str, **env: str) -> str:
    """Run a Bash script to its end, and return what it printed, fit to show.

    Raises:
        OSError: It failed, with the end of what it printed as the message, or took too long.
    """
    try:
        result = await workspace.run(["bash", "-euc", script], env=env, timeout=_TIMEOUT_SECONDS)
    except (SmolError, WorkspaceError) as error:  # Such as too much output, or a script that hangs.
        raise OSError(str(error)) from error
    if result.exit_code:
        raise OSError(printable(result.stdout + result.stderr).strip()[-2000:])
    return printable(result.stdout)


async def read_file(workspace: Workspace, path: str) -> bytes:
    """Take a file out of a workspace.

    Raises:
        OSError: There is none, it is too large, or the workspace does not answer.
    """
    try:
        size = (await workspace.stat(path)).size
        if size is None or size > _MOST_BYTES:
            message = f"`{path}` is too large to take out of the workspace"
            raise OSError(message)
        return await workspace.read_bytes(path)
    except (SmolError, WorkspaceError) as error:
        raise OSError(str(error)) from error
