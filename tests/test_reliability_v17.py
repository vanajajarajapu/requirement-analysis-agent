from types import SimpleNamespace as S
from utils.reliability import inspect_reliability

def test_numeric_flags():
    a=S(functional_requirements=[S(requirement_id='FR1',description='Discount 10%')],non_functional_requirements=[],business_rules=[])
    r=inspect_reliability('Discount 5%. Maximum $200.',a)
    assert len(r['warnings'])==2
    assert r['evidence'][0]['status']=='manual review'

def test_verbatim():
    a=S(functional_requirements=[S(requirement_id='FR1',description='Discount 5%')],non_functional_requirements=[],business_rules=['Maximum $200'])
    r=inspect_reliability('Discount 5%. Maximum $200.',a)
    assert not r['warnings']
    assert r['evidence'][0]['status']=='verbatim'
