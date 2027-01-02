"""The provider and language model that the settings name."""

import inspect
from contextlib import asynccontextmanager
from typing import Any, override
lazy from collections.abc import AsyncGenerator

from pydantic_ai.exceptions import UserError
from pydantic_ai.models import Model, ModelRequestParameters, StreamedResponse, infer_model
from pydantic_ai.models.claude_agent import ClaudeAgentModel
from pydantic_ai.providers import Provider, infer_provider_class
from pydantic_ai.providers.claude_agent import ClaudeAgentProvider
lazy from pydantic_ai.messages import ModelMessage
lazy from pydantic_ai.settings import ModelSettings
lazy from pydantic_ai.tools import RunContext

from ontofora_factory.refusal import RefusedError
lazy from ontofora_factory.settings import Settings

_CLAUDE_AGENT = "claude-agent"


def model_of(settings: Settings) -> Model:
    """Make the model that the settings name, with its key from factory's environment.

    Raises:
        RefusedError: There is no such model, its key is missing, or it takes no `base_url`.
    """
    provider, _, name = settings.model.partition(":")

    def at_base_url(provider: str) -> Provider[Any]:
        kind = infer_provider_class(provider)
        if "base_url" not in inspect.signature(kind).parameters:
            message = f"`{provider}` takes no `base_url`"
            raise UserError(message)
        return kind(base_url=settings.base_url)  # ty: ignore[unknown-argument] - just looked up.

    try:
        if settings.base_url is not None:
            return infer_model(settings.model, provider_factory=at_base_url)
        if provider == _CLAUDE_AGENT:
            # The folder is one that says nothing: the model hears of it, and works elsewhere.
            return _PricedClaudeAgent(name, provider=ClaudeAgentProvider(cwd="/"))
        return infer_model(settings.model)
    except (ImportError, UserError, ValueError) as error:
        message = f"cannot use the model `{settings.model}`: {error}"
        raise RefusedError(message) from error


class _PricedClaudeAgent(ClaudeAgentModel):
    """Claude Code with a person's own login, at the prices of Anthropic's API.

    PydanticAI knows no price for it, as a plan has none. The cost then says what the work is worth.
    """

    @override
    @asynccontextmanager
    async def request_stream(
        self,
        messages: list[ModelMessage],
        model_settings: ModelSettings | None,
        model_request_parameters: ModelRequestParameters,
        run_context: RunContext[object] | None = None,
    ) -> AsyncGenerator[StreamedResponse]:
        async with super().request_stream(
            messages, model_settings, model_request_parameters, run_context
        ) as response:
            response.pricing_provider = "anthropic"  # noqa: V101 - PydanticAI reads it.
            yield response
