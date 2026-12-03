import json
from agents.staged_analysis import run_stages
from providers.mock_provider import MockLLMProvider
from utils.result_cache import ResultCache
from schemas.requirement_schema import RequirementAnalysis

def test_balanced():
    data=json.loads(MockLLMProvider().invoke(['sample'])); calls=[]; progress=[]
    def invoke(schema,prompt):
        calls.append(prompt); return json.dumps({k:data[k] for k in schema.model_fields})
    result, stages=run_stages('Customer adds device.',invoke,'balanced',lambda *a:progress.append(a))
    assert len(calls)==len(stages)==3 and len(progress)==4
    assert result.functional_requirements

def test_cache(tmp_path):
    cache=ResultCache(tmp_path); a=RequirementAnalysis.model_validate_json(MockLLMProvider().invoke(['sample']))
    key=cache.key('sample','quick','model',{})
    assert key!=cache.key('sample','balanced','model',{})
    cache.put(key,a,{'analysis_complete':False}); assert cache.get(key) is None
    cache.put(key,a,{'analysis_complete':True}); assert cache.get(key)[0]==a
    (tmp_path/(key+'.json')).write_text('broken'); assert cache.get(key) is None
