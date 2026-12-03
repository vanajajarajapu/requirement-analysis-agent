from unittest.mock import patch
import pytest
from providers.base_provider import BaseProvider
from providers.provider_factory import create_provider
from providers.mock_provider import MockLLMProvider
from utils.exceptions import ConfigurationError


def test_mock():
    assert isinstance(create_provider('mock'), MockLLMProvider)


def test_mock_contract():
    assert isinstance(create_provider('mock'), BaseProvider)


def test_ollama_selection():
    with patch('providers.ollama_provider.ChatOllama') as model:
        provider = create_provider('ollama', 'detailed', 'qwen2.5:3b')
        assert isinstance(provider, BaseProvider)
        assert model.call_args.kwargs['model'] == 'qwen2.5:3b'
        assert model.call_args.kwargs['num_ctx'] == 8192


@pytest.mark.parametrize('name,mode', [('unknown','quick'), ('mock','invalid')])
def test_invalid(name, mode):
    with pytest.raises(ConfigurationError):
        create_provider(name, mode)
