
import os

from pathlib import Path

from dotenv import load_dotenv

from utils.exceptions import ConfigurationError


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


LLM_PROVIDER = os.getenv(
    "LLM_PROVIDER",
    "ollama"
).strip().lower()


REPORT_DIR = BASE_DIR / "reports"


def validate_configuration(provider=None):

    provider = LLM_PROVIDER if provider is None else provider

    supported_providers = ["mock", "ollama"]

    if provider not in supported_providers:

        raise ConfigurationError(
            f"Unsupported provider: {provider}"
        )

    try:

        REPORT_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

    except OSError as error:

        raise ConfigurationError(
            "Unable to create reports directory."
        ) from error


ANALYSIS_MODES = {"quick": (4096, 1536), "balanced": (4096, 1536), "detailed": (4096, 1024)}
