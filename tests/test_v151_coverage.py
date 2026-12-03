import pytest
from agents.requirement_agent import RequirementAnalysisAgent

@pytest.mark.parametrize('requirement', [
    'A telecom customer adds a device to a cart and applies a promotional code.',
    'A healthcare payer verifies member eligibility before adjudicating a claim.',
])
@pytest.mark.parametrize('recover', [True, False])
def test_corrective_retry(monkeypatch, analysis, requirement, recover):
    agent = RequirementAnalysisAgent(provider_name='mock')
    agent.provider_name = 'ollama'
    full = analysis.model_dump()
    full.update(functional_requirements=[dict(requirement_id='FR1', description=requirement, priority='High', testable=True)], acceptance_criteria=[dict(criterion_id='AC1', given='Valid input', when='Request submitted', then='Stated behavior occurs')], clarification_questions=['What validation rules apply?'], negative_scenarios=['Invalid input'])
    empty = {k: [] if isinstance(v, list) else v for k,v in full.items()}
    import json
    responses = iter([json.dumps(empty), json.dumps(full if recover else empty)])
    monkeypatch.setattr(agent.provider, 'invoke', lambda messages: next(responses))
    result = agent.analyze(requirement)
    assert agent.metrics['semantic_retries'] == 1
    assert agent.metrics['analysis_complete'] is recover
    assert bool(result.functional_requirements) is recover
