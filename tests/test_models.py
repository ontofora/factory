"""Which model the settings name, without asking it anything."""

import pytest
from pydantic_ai.models.claude_agent import ClaudeAgentModel

from ontofora_factory.agents.models import model_of
from ontofora_factory.refusal import RefusedError
from ontofora_factory.settings import Settings


def test_spec_settings__claude_with_a_persons_own_login() -> None:
    model = model_of(Settings())

    assert isinstance(model, ClaudeAgentModel)
    assert model.model_name == "claude-opus-5-6"


def test_spec_settings__a_provider_at_another_address(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ZAI_API_KEY", "x")
    address = "https://api.z.ai/api/coding/paas/v4"

    model = model_of(Settings(model="zai:glm-5.4", base_url=address))

    assert (model.system, model.model_name, str(model.base_url).rstrip("/")) == (
        "zai",
        "glm-5.4",
        address,
    )


@pytest.mark.parametrize(
    ("settings", "says"),
    [
        (Settings(model="zai:glm-5.4"), "ZAI_API_KEY"),
        (Settings(model="nobody:x"), "nobody"),
        (Settings(model="nobody:x", base_url="https://example.com"), "nobody"),
        (Settings(base_url="https://example.com"), "takes no `base_url`"),
    ],
)
def test_spec_settings__a_model_that_cannot_be_used(
    settings: Settings, says: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("ZAI_API_KEY", raising=False)

    with pytest.raises(RefusedError, match=says):
        model_of(settings)
