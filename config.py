
import os

from pathlib import Path

from dotenv import load_dotenv

from utils.exceptions import ConfigurationError


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


LLM_PROVIDER = os.getenv(
    "LLM_PROVIDER",
    "mock"
).strip().lower()


REPORT_DIR = BASE_DIR / "reports"


def validate_configuration():

    supported_providers = ["mock"]

    if LLM_PROVIDER not in supported_providers:

        raise ConfigurationError(
            f"Unsupported provider: {LLM_PROVIDER}"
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
