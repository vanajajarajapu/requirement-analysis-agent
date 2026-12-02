import pytest
from unittest.mock import Mock
from agents.requirement_agent import RequirementAnalysisAgent
from utils.validators import validate_requirement
from utils.exceptions import (
    InputValidationError, ResponseValidationError, ProviderError,
    TransientProviderError, ProviderTimeoutError,
)
from utils.retry_handler import invoke_with_retry

REQUIREMENT = "Customer can apply a promotional code."


def test_valid_requirement():
    assert validate_requirement(REQUIREMENT) == REQUIREMENT


@pytest.mark.parametrize("invalid_input", [
    "", "   ", None, 123, "Login", "A" * 20001,
    "Invalid\x00requirement",
])
def test_invalid_requirements(invalid_input):
    with pytest.raises(InputValidationError):
        validate_requirement(invalid_input)


def test_successful_analysis():
    result = RequirementAnalysisAgent().analyze(REQUIREMENT)
    assert result.requirement_quality_score == 60


def test_invalid_json_response():
    agent = RequirementAnalysisAgent()
    agent.provider = Mock()
    agent.provider.invoke.return_value = "Invalid JSON"
    with pytest.raises(ResponseValidationError):
        agent.analyze(REQUIREMENT)


def test_invalid_schema_response():
    agent = RequirementAnalysisAgent()
    agent.provider = Mock()
    agent.provider.invoke.return_value = '{"requirement_quality_score": 150}'
    with pytest.raises(ResponseValidationError):
        agent.analyze(REQUIREMENT)


def test_transient_failure_recovery():
    provider = Mock()
    provider.invoke.side_effect = [
        TransientProviderError("Temporary failure"), "Successful response"
    ]
    assert invoke_with_retry(provider, ["Sample prompt"]) == "Successful response"
    assert provider.invoke.call_count == 2


def test_retry_exhaustion():
    provider = Mock()
    provider.invoke.side_effect = ProviderTimeoutError("Request timed out")
    with pytest.raises(ProviderTimeoutError):
        invoke_with_retry(provider, ["Sample prompt"])
    assert provider.invoke.call_count == 3


def test_permanent_failure_not_retried():
    provider = Mock()
    provider.invoke.side_effect = ProviderError("Permanent failure")
    with pytest.raises(ProviderError):
        invoke_with_retry(provider, ["Sample prompt"])
    assert provider.invoke.call_count == 1
