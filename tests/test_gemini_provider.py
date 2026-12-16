import logging
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from google.genai import errors

from app.infrastructure.ai.gemini_provider import (
    AIProviderError,
    GeminiProvider,
)


@pytest.mark.asyncio
async def test_generate_embeddings_uses_1536_dimensions(monkeypatch):
    response = SimpleNamespace(
        embeddings=[SimpleNamespace(values=[0.1] * 1536)]
    )
    embed_content = AsyncMock(return_value=response)
    aio_client = SimpleNamespace(
        models=SimpleNamespace(embed_content=embed_content),
        aclose=AsyncMock(),
    )
    monkeypatch.setattr(
        "app.infrastructure.ai.gemini_provider.genai.Client",
        lambda **kwargs: SimpleNamespace(aio=aio_client),
    )

    provider = GeminiProvider(
        api_key="test-key",
        chat_model="test-chat-model",
        embedding_model="gemini-embedding-001",
    )

    embeddings = await provider.generate_embeddings(["text"])

    assert len(embeddings[0]) == 1536
    assert (
        embed_content.call_args.kwargs["config"].output_dimensionality
        == 1536
    )


@pytest.mark.asyncio
async def test_generate_answer_logs_upstream_status_without_error_body(
    monkeypatch,
    caplog,
):
    api_error = errors.APIError(
        403,
        {
            "error": {
                "status": "PERMISSION_DENIED",
                "message": "sensitive upstream message",
            }
        },
    )
    generate_content = AsyncMock(side_effect=api_error)
    aio_client = SimpleNamespace(
        models=SimpleNamespace(generate_content=generate_content),
        aclose=AsyncMock(),
    )
    monkeypatch.setattr(
        "app.infrastructure.ai.gemini_provider.genai.Client",
        lambda **kwargs: SimpleNamespace(aio=aio_client),
    )

    provider = GeminiProvider(
        api_key="test-key",
        chat_model="test-chat-model",
        embedding_model="test-embedding-model",
    )

    with caplog.at_level(
        logging.ERROR,
        logger="app.infrastructure.ai.gemini_provider",
    ):
        with pytest.raises(AIProviderError, match="Failed to generate"):
            await provider.generate_answer("question", "context")

    assert "HTTP 403" in caplog.text
    assert "PERMISSION_DENIED" in caplog.text
    assert "sensitive upstream message" not in caplog.text
