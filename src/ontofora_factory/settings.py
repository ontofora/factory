"""What the host decides (`spec-settings`), and where factory keeps its own files."""

import os
import tomllib
from pathlib import Path

from pydantic import BaseModel, ConfigDict, PositiveFloat, PositiveInt, ValidationError

from ontofora_factory.refusal import RefusedError


class Budget(BaseModel):
    """What a lead and its workers may use in one session. A handoff says what they did use."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    requests: PositiveInt = 100
    """To the model."""
    minutes: PositiveInt = 60
    """Of work."""
    cost: PositiveFloat = 5
    """In dollars. It bounds nothing when the price of the model is not known."""


class Settings(Budget):
    """The host's `config.toml`. No project or agent can change it."""

    model: str = "claude-agent:claude-opus-5-6"
    """PydanticAI's name for it: the provider, a colon, and the provider's own name."""
    base_url: str | None = None
    """Where the provider is, if not at its usual address."""
    domains: tuple[str, ...] = ()
    """What a session may reach beside factory's own list, each with its subdomains."""


def read_settings() -> Settings:
    """Read `~/.config/factory/config.toml`. Without that file, all settings have their default.

    Raises:
        RefusedError: It is not valid TOML, or a setting in it is wrong or unknown.
    """
    file = _base("XDG_CONFIG_HOME", ".config") / "config.toml"
    try:
        return Settings.model_validate(tomllib.loads(file.read_text()) if file.exists() else {})
    except (tomllib.TOMLDecodeError, ValidationError) as error:
        message = f"{file} is wrong: {error}"
        raise RefusedError(message) from error


def state_folder(repository_name: str) -> Path:
    """Make the folder for the clone, locks and records of `owner/name`, for this user only."""
    base = _base("XDG_STATE_HOME", ".local/state")
    base.mkdir(mode=0o700, parents=True, exist_ok=True)
    folder = base / repository_name
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _base(variable: str, default: str) -> Path:
    # https://specifications.freedesktop.org/basedir-spec/latest/
    return Path(os.environ.get(variable) or Path.home() / default) / "factory"
