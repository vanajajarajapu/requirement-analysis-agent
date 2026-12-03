from types import SimpleNamespace as S
from utils.rtm import build_rtm, matches
from utils.document_loader import extract_document, combine_sections

def test_many_to_many():
    source='FR-002: Customers shall apply promotional codes to their cart.\nFR-003: Display discounted order total.\nAC-002: Given a valid promotional code, when the customer applies it, then the discounted order total shall be displayed.'
    rows,_=build_rtm(source,S(acceptance_criteria=[],functional_requirements=[],non_functional_requirements=[],business_rules=[],risks=[]))
    assert [r['source_ac'] for r in rows]==['AC-002','AC-002']

def test_numeric_and_negative():
    assert not matches('Display total within 2 seconds','Display total')
    assert not matches('Display error when code invalid','Display total when code valid')

def test_origin_and_duplicate():
    source='FR-001: Add device.\nFR-001: Remove device.'
    rows,flags=build_rtm(source,S(acceptance_criteria=[],functional_requirements=[],non_functional_requirements=[],business_rules=[],risks=[]),[dict(filename='a.txt',location='Text',text=source)])
    assert len(rows)==2 and flags and rows[0]['origin']=='a.txt / Text'
