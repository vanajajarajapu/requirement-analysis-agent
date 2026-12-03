from unittest.mock import patch, Mock
import httpx
import pytest
from providers.ollama_provider import OllamaProvider
from utils.exceptions import ProviderError, ProviderTimeoutError, TransientProviderError, ConfigurationError

@pytest.fixture
def provider():
    with patch("providers.ollama_provider.ChatOllama") as model:
        instance = OllamaProvider()
        yield instance, model.return_value

def test_text_response(provider):
    instance, model = provider
    model.invoke.return_value = Mock(content='{}')
    assert instance.invoke(["sample"]) == '{}'
    model.invoke.assert_called_once_with(["sample"])

@pytest.mark.parametrize("error, expected", [
    (httpx.ReadTimeout("timeout"), ProviderTimeoutError),
    (httpx.ConnectError("offline"), TransientProviderError),
    (RuntimeError("failure"), ProviderError),
])
def test_provider_errors(provider, error, expected):
    instance, model = provider
    model.invoke.side_effect = error
    with pytest.raises(expected):
        instance.invoke([])

def test_non_text(provider):
    instance, model = provider
    model.invoke.return_value = Mock(content=[])
    with pytest.raises(ProviderError):
        instance.invoke([])

def test_invalid_timeout(monkeypatch):
    monkeypatch.setenv("OLLAMA_TIMEOUT", "invalid")
    with pytest.raises(ConfigurationError):
        OllamaProvider()
