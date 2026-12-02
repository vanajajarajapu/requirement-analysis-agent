
import json

from datetime import datetime
from uuid import uuid4

from langchain_core.output_parsers import (
    PydanticOutputParser
)

from langchain_core.exceptions import (
    OutputParserException
)

from pydantic import ValidationError

from schemas.requirement_schema import (
    RequirementAnalysis
)

from prompts.requirement_prompt import (
    requirement_prompt
)

from providers.mock_provider import MockLLMProvider

from config import (
    LLM_PROVIDER,
    REPORT_DIR,
    validate_configuration
)

from utils.exceptions import (
    ProviderError,
    ResponseValidationError,
    ReportGenerationError
)

from utils.validators import validate_requirement

from utils.logger import get_logger

from utils.retry_handler import invoke_with_retry


logger = get_logger(__name__)


class RequirementAnalysisAgent:

    def __init__(self):

        validate_configuration()

        logger.info(
            "Initializing Requirement Analysis Agent"
        )

        self.parser = PydanticOutputParser(
            pydantic_object=RequirementAnalysis
        )

        self.prompt = requirement_prompt

        self.provider = MockLLMProvider()

        logger.info(
            "Provider initialized: %s",
            LLM_PROVIDER
        )


    def analyze(self, requirement: str):

        request_id = uuid4().hex[:8]

        logger.info(
            "Request %s: Analysis started",
            request_id
        )

        # STEP 1: INPUT VALIDATION

        requirement = validate_requirement(
            requirement
        )

        logger.info(
            "Request %s: Input validated",
            request_id
        )


        # STEP 2: PROMPT CONSTRUCTION

        messages = self.prompt.format_messages(
            requirement=requirement,
            format_instructions=(
                self.parser.get_format_instructions()
            )
        )

        logger.info(
            "Request %s: Prompt constructed",
            request_id
        )


        # STEP 3: PROVIDER EXECUTION

        try:

            raw_response = invoke_with_retry(
                self.provider,
                messages
            )

        except ProviderError:

            logger.error(
                "Request %s: Provider failure",
                request_id
            )

            raise

        except Exception as error:

            logger.error(
                "Request %s: Unexpected provider failure",
                request_id
            )

            raise ProviderError(
                "Unable to complete provider request."
            ) from error


        # STEP 4: RESPONSE VALIDATION

        try:

            if not isinstance(raw_response, str):

                raise TypeError(
                    "Provider response must be a string."
                )

            response_data = json.loads(raw_response)

            analysis = RequirementAnalysis.model_validate(
                response_data
            )

        except (
            OutputParserException,
            ValidationError,
            json.JSONDecodeError,
            TypeError
        ) as error:

            logger.error(
                "Request %s: Invalid provider response",
                request_id
            )

            raise ResponseValidationError(
                "Provider returned an invalid "
                "requirement analysis response."
            ) from error


        logger.info(
            "Request %s: Analysis completed",
            request_id
        )

        return analysis


    def save_report(self, analysis):

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        report_id = uuid4().hex[:8]

        file_name = (
            f"requirement_analysis_"
            f"{timestamp}_{report_id}.json"
        )

        file_path = REPORT_DIR / file_name

        report_data = {

            "metadata": {

                "report_id": report_id,

                "provider": LLM_PROVIDER,

                "simulated": LLM_PROVIDER == "mock",

                "generated_at": (
                    datetime.now().isoformat()
                )
            },

            "analysis": analysis.model_dump(
                mode="json"
            )
        }

        try:

            with open(
                file_path,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    report_data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

        except (OSError, TypeError) as error:

            logger.error(
                "Report %s: Report generation failed",
                report_id
            )

            raise ReportGenerationError(
                "Unable to save analysis report."
            ) from error

        logger.info(
            "Report %s: Generated successfully",
            report_id
        )

        return file_path
