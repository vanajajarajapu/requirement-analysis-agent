import os
from providers.base_provider import BaseProvider
from config import ANALYSIS_MODES
import httpx
from langchain_ollama import ChatOllama
from schemas.requirement_schema import RequirementAnalysis
from utils.exceptions import ConfigurationError, ProviderError, ProviderTimeoutError, TransientProviderError


class OllamaProvider(BaseProvider):
    def __init__(self, mode="quick", model_name=None):
        self.model_name = model_name or os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
        self.metrics = {}
        self.attempts = 0
        if mode not in ANALYSIS_MODES:
            raise ConfigurationError("Invalid analysis mode.")
        context, output = ANALYSIS_MODES[mode]
        try:
            timeout = float(os.getenv("OLLAMA_TIMEOUT", "300"))
            temperature = float(os.getenv("OLLAMA_TEMPERATURE", "0"))
            if not 0 < timeout <= 900 or not 0 <= temperature <= 1:
                raise ValueError("Invalid timeout or temperature")
            self.model = ChatOllama(
                model=self.model_name,
                base_url="http://localhost:11434",
                temperature=temperature,
                format=RequirementAnalysis.model_json_schema(),
                num_ctx=context,
                keep_alive=os.getenv("OLLAMA_KEEP_ALIVE", "30m"),
                num_predict=output,
                client_kwargs={"timeout": timeout},
            )
        except (ValueError, TypeError) as error:
            raise ConfigurationError("Invalid Ollama configuration.") from error

    def invoke_structured(self, schema, messages):
        return self.invoke(messages, schema=schema)

    def invoke(self, messages, schema=None):
        self.attempts += 1
        self.metrics = {}
        try:
            response = (self.model.bind(format=schema.model_json_schema()) if schema else self.model).invoke(messages)
        except httpx.TimeoutException as error:
            raise ProviderTimeoutError("Ollama request timed out.") from error
        except httpx.TransportError as error:
            raise TransientProviderError("Unable to connect to local Ollama.") from error
        except Exception as error:
            raise ProviderError("Ollama request failed.") from error
        if not isinstance(response.content, str):
            raise ProviderError("Ollama returned non-text content.")
        metadata = response.response_metadata
        metadata = metadata if isinstance(metadata, dict) else {}
        usage = response.usage_metadata
        usage = usage if isinstance(usage, dict) else {}
        count = metadata.get("eval_count", usage.get("output_tokens"))
        duration = metadata.get("eval_duration")
        load = metadata.get("load_duration")
        self.metrics = {
            "input_tokens": metadata.get("prompt_eval_count", usage.get("input_tokens")),
            "output_tokens": count,
            "tokens_per_second": count * 1e9 / duration if count is not None and duration else None,
            "load_seconds": load / 1e9 if load is not None else None,
            "retry_count": self.attempts - 1,
        }
        return response.content
