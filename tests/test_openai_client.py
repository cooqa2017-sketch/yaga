"""Tests for the OpenAI client utility module"""

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from src.utils import openai_client


def build_response(content: str):
    message = SimpleNamespace(content=content)
    choice = SimpleNamespace(message=message)
    return SimpleNamespace(choices=[choice])


@pytest.fixture(autouse=True)
def set_api_key(monkeypatch):
    """Ensure OPENAI_API_KEY is always set for tests"""
    monkeypatch.setenv("OPENAI_API_KEY", "test-api-key")


@pytest.fixture
def mock_openai_clients(monkeypatch):
    """Mock the OpenAI and AsyncOpenAI clients"""
    sync_client = MagicMock()
    async_client = MagicMock()

    sync_create = MagicMock()
    async_create = AsyncMock()

    sync_client.chat.completions.create = sync_create
    async_client.chat.completions.create = async_create

    monkeypatch.setattr(openai_client, "OpenAI", MagicMock(return_value=sync_client))
    monkeypatch.setattr(openai_client, "AsyncOpenAI", MagicMock(return_value=async_client))

    return SimpleNamespace(
        sync_client=sync_client,
        async_client=async_client,
        sync_create=sync_create,
        async_create=async_create,
    )


def test_client_initialization_without_api_key(monkeypatch):
    """OpenAIClient should raise when API key is missing"""
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(openai_client.OpenAIAuthenticationError):
        openai_client.OpenAIClient()


def test_send_prompt_success(mock_openai_clients):
    """send_prompt should return assistant text when call succeeds"""
    mock_openai_clients.sync_create.return_value = build_response("hola")

    client = openai_client.OpenAIClient()
    result = client.send_prompt(
        "Translate 'hello' to Spanish",
        system_message="You are a translator",
    )

    assert result == "hola"
    mock_openai_clients.sync_create.assert_called_once()
    _, kwargs = mock_openai_clients.sync_create.call_args

    assert kwargs["model"] == openai_client.OpenAIClient.DEFAULT_MODEL
    assert kwargs["messages"][0]["role"] == "system"
    assert kwargs["messages"][1]["role"] == "user"


def test_send_prompt_validates_prompt(mock_openai_clients):
    """send_prompt should reject empty prompts"""
    client = openai_client.OpenAIClient()
    with pytest.raises(openai_client.OpenAIValidationError):
        client.send_prompt("   ")


def test_send_prompt_retries_then_succeeds(mock_openai_clients, monkeypatch):
    """Retry logic should recover from transient rate limit errors"""

    class DummyRateLimitError(Exception):
        pass

    monkeypatch.setattr(openai_client, "RateLimitError", DummyRateLimitError)
    monkeypatch.setattr(openai_client.time, "sleep", lambda *_: None)

    mock_openai_clients.sync_create.side_effect = [
        DummyRateLimitError("rate limited"),
        build_response("retry-success"),
    ]

    client = openai_client.OpenAIClient()
    result = client.send_prompt("Hello")

    assert result == "retry-success"
    assert mock_openai_clients.sync_create.call_count == 2


def test_send_prompt_rate_limit_failure(mock_openai_clients, monkeypatch):
    """Rate limit errors should raise OpenAIRateLimitError when retries exhausted"""

    class DummyRateLimitError(Exception):
        pass

    monkeypatch.setattr(openai_client, "RateLimitError", DummyRateLimitError)
    monkeypatch.setattr(openai_client.time, "sleep", lambda *_: None)

    mock_openai_clients.sync_create.side_effect = DummyRateLimitError("still limited")

    client = openai_client.OpenAIClient(max_retries=1)

    with pytest.raises(openai_client.OpenAIRateLimitError):
        client.send_prompt("Hello")


def test_send_prompt_network_failure(mock_openai_clients, monkeypatch):
    """Network errors should raise OpenAINetworkError"""

    class DummyNetworkError(Exception):
        pass

    monkeypatch.setattr(openai_client, "APIConnectionError", DummyNetworkError)
    monkeypatch.setattr(openai_client.time, "sleep", lambda *_: None)

    mock_openai_clients.sync_create.side_effect = DummyNetworkError("network down")

    client = openai_client.OpenAIClient(max_retries=0)

    with pytest.raises(openai_client.OpenAINetworkError):
        client.send_prompt("Hello")


@pytest.mark.asyncio
async def test_send_prompt_async_success(mock_openai_clients):
    """send_prompt_async should await AsyncOpenAI client and return text"""
    mock_openai_clients.async_create.return_value = build_response("hola-async")

    client = openai_client.OpenAIClient()
    result = await client.send_prompt_async("Translate hello")

    assert result == "hola-async"
    mock_openai_clients.async_create.assert_awaited_once()


@pytest.mark.asyncio
async def test_send_prompt_async_rate_limit_failure(mock_openai_clients, monkeypatch):
    """Async retry exhaustion should surface as OpenAIRateLimitError"""

    class DummyRateLimitError(Exception):
        pass

    monkeypatch.setattr(openai_client, "RateLimitError", DummyRateLimitError)

    async def fake_sleep(_):
        return None

    monkeypatch.setattr(openai_client, "asyncio", SimpleNamespace(sleep=fake_sleep))

    mock_openai_clients.async_create.side_effect = DummyRateLimitError("rate limit")

    client = openai_client.OpenAIClient(max_retries=0)

    with pytest.raises(openai_client.OpenAIRateLimitError):
        await client.send_prompt_async("Hello async")


def test_translate_builds_prompt(mock_openai_clients):
    """translate helper should format prompt and system message"""
    mock_openai_clients.sync_create.return_value = build_response("hola formal")

    client = openai_client.OpenAIClient()
    result = client.translate(
        "Hello",
        target_language="Spanish",
        source_language="English",
        style="formal",
        audience="business",
    )

    assert result == "hola formal"

    _, kwargs = mock_openai_clients.sync_create.call_args
    messages = kwargs["messages"]

    assert "Spanish" in messages[0]["content"]  # system message should mention target language
    assert "from English" in messages[1]["content"]
