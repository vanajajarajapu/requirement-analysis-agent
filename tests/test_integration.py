import json
import pytest
from unittest.mock import Mock
from schemas.requirement_schema import RequirementAnalysis
from utils.exceptions import ResponseValidationError, ProviderError, ReportGenerationError


def test_mock_contract(analysis):
    assert isinstance(analysis, RequirementAnalysis)
    assert analysis.requirement_quality_score == 60
    assert len(analysis.functional_requirements) == 3
    assert len(analysis.risks) == 3


def test_mock_is_fixed(agent, requirement):
    assert agent.analyze(requirement) == agent.analyze('Customer can reset a forgotten password.')


def test_json_report(agent, analysis):
    path = agent.save_report(analysis)
    data = json.loads(path.read_text(encoding='utf-8'))
    assert data['metadata']['simulated'] is True
    assert data['metadata']['provider'] == 'mock'
    assert RequirementAnalysis.model_validate(data['analysis']) == analysis


def test_unique_reports(agent, analysis):
    assert agent.save_report(analysis) != agent.save_report(analysis)


def test_report_failure(agent, analysis, monkeypatch, tmp_path):
    import agents.requirement_agent as module
    monkeypatch.setattr(module, 'REPORT_DIR', tmp_path / 'missing')
    with pytest.raises(ReportGenerationError):
        agent.save_report(analysis)


@pytest.mark.parametrize('response', [None, [], 'null', '{}', 'not JSON'])
def test_bad_provider_response(agent, requirement, response):
    agent.provider = Mock()
    agent.provider.invoke.return_value = response
    with pytest.raises(ResponseValidationError):
        agent.analyze(requirement)


def test_unexpected_provider_failure(agent, requirement):
    agent.provider = Mock()
    agent.provider.invoke.side_effect = RuntimeError('test failure')
    with pytest.raises(ProviderError):
        agent.analyze(requirement)
    assert agent.provider.invoke.call_count == 1
