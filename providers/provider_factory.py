from config import ANALYSIS_MODES
from providers.mock_provider import MockLLMProvider
from utils.exceptions import ConfigurationError


def create_provider(name, mode="quick", model_name=None):
    if mode not in ANALYSIS_MODES:
        raise ConfigurationError("Invalid analysis mode.")
    if name == "mock":
        return MockLLMProvider()
    if name == "ollama":
        from providers.ollama_provider import OllamaProvider
        return OllamaProvider(mode=mode, model_name=model_name)
    raise ConfigurationError(f"Unsupported provider: {name}")
