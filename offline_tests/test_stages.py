import json
import pytest
from agents.staged_analysis import run_stages, coverage_score, STAGES
from providers.mock_provider import MockLLMProvider

def fixture():
    return json.loads(MockLLMProvider().invoke(['sample']))

def test_five_stages():
    data = fixture(); calls=[]
    def invoke(schema, prompt):
        calls.append(prompt)
        return json.dumps({k:data[k] for k in schema.model_fields})
    result, stages = run_stages('Customer adds device and applies code.', invoke)
    assert len(calls)==len(stages)==5
    assert coverage_score(result)==100
    assert result.requirement_quality_score==60

def test_repair():
    data=fixture(); calls=[]
    def invoke(schema,prompt):
        calls.append(prompt)
        return '{}' if len(calls)==1 else json.dumps({k:data[k] for k in schema.model_fields})
    _, stages=run_stages('Payer verifies eligibility before adjudication.',invoke)
    assert len(calls)==6 and stages[0]['corrective_retries']==1

def test_bounded_failure():
    calls=[]
    def invoke(schema,prompt):
        calls.append(prompt); return '{}'
    with pytest.raises(ValueError): run_stages('Customer adds device.',invoke)
    assert len(calls)==2
