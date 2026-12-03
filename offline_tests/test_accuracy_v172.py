from types import SimpleNamespace as S
from utils.accuracy import review_accuracy

def analysis(fr=(),nfr=(),br=(),ac=(),summary=''):
    return S(functional_requirements=[S(requirement_id='FR',description=x) for x in fr],non_functional_requirements=[S(requirement_id='NFR',description=x) for x in nfr],business_rules=list(br),acceptance_criteria=list(ac),requirement_summary=summary)

def test_invented_policies():
    r=review_accuracy('Customers shall apply promotional discounts.',analysis(fr=['Apply promotional code'],nfr=['Codes do not stack and expire.']))
    assert any('promotional code' in w for w in r['warnings'])
    assert any('stacking' in w for w in r['warnings'])
    assert any('classification' in w for w in r['warnings'])

def test_grounded_policy():
    r=review_accuracy('Promotional codes expire.',analysis(br=['Promotional codes expire.']))
    assert not any('unsupported' in w for w in r['warnings'])

def test_coverage():
    r=review_accuracy('Add mobile devices. Premium customers receive 5% discount.',analysis(fr=['Add mobile devices.']))
    assert r['source_coverage'][0]['candidate_requirement']=='FR'
    assert r['source_coverage'][1]['status']=='review possible omission'

def test_acceptance():
    r=review_accuracy('Add mobile devices.',analysis(fr=['Add mobile devices.'],ac=[S(criterion_id='AC1',given='Cart',when='Add mobile devices',then='Devices added')]))
    assert r['source_coverage'][0]['candidate_acceptance_criterion']=='AC1'
    assert not r['warnings']
