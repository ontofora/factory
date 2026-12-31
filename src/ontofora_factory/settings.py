"""What the host decides (`spec-settings`), and where factory keeps its own files."""

import os
import tomllib
from pathlib import Path

from pydantic import BaseModel, ConfigDict, PositiveInt, ValidationError

from ontofora_factory.refusal import RefusedError


class Settings(BaseModel):
    """The host's `config.toml`. No project or agent can change it."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    model: str = "claude-agent:claude-opus-5-6"
    base_url: str | None = None
    requests: PositiveInt = 100
    minutes: PositiveInt = 60
    hosts: tuple[str, ...] = ()
    """What a session may reach beside factory's own list, each with its subdomains."""


def read_settings() -> Settings:
    """The settings in `~/.config/factory/config.toml`, or the defaults when it is not there.

    Raises:
        RefusedError: There is something wrong in it.
    """
    file = _base("XDG_CONFIG_HOME", ".config") / "config.toml"
    try:
        return Settings.model_validate(tomllib.loads(file.read_text()) if file.exists() else {})
    except (tomllib.TOMLDecodeError, ValidationError) as error:
        message = f"{file} is wrong: {error}"
        raise RefusedError(message) from error


def state_folder(repository: str) -> Path:
    """Where factory keeps its clone, locks and records of `owner/name`: for its user only."""
    base = _base("XDG_STATE_HOME", ".local/state")
    base.mkdir(mode=0o700, parents=True, exist_ok=True)
    folder = base / repository
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _base(variable: str, default: str) -> Path:
    # https://specifications.freedesktop.org/basedir-spec/latest/
    return Path(os.environ.get(variable) or Path.home() / default) / "factory"
