from unittest.mock import patch, Mock
import pytest
from providers.ollama_provider import OllamaProvider
from utils.exceptions import ConfigurationError

@pytest.mark.parametrize('mode,context,output', [('quick',4096,2048),('detailed',8192,4096)])
def test_mode_limits(mode, context, output):
    with patch('providers.ollama_provider.ChatOllama') as model:
        OllamaProvider(mode)
        assert model.call_args.kwargs['num_ctx'] == context
        assert model.call_args.kwargs['num_predict'] == output

def test_metrics():
    with patch('providers.ollama_provider.ChatOllama') as model:
        provider = OllamaProvider()
        model.return_value.invoke.return_value = Mock(content='{}', response_metadata={'eval_count': 100, 'eval_duration': 5_000_000_000, 'prompt_eval_count': 50}, usage_metadata={})
        assert provider.invoke([]) == '{}'
        assert provider.metrics['tokens_per_second'] == 20
        assert provider.metrics['input_tokens'] == 50
        assert provider.metrics['retry_count'] == 0

def test_invalid_mode():
    with pytest.raises(ConfigurationError):
        OllamaProvider('invalid')
