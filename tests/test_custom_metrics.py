from evaluations.custom_metrics import deterministic_checks, score_consistency


def test_missing_numbers():
    r = deterministic_checks('Discount 5%, cap $200', {'business_rules':['Discount 5%']})
    assert r['missing_numeric_literals'] == ['$200']


def test_unsupported_numbers():
    assert deterministic_checks('Discount 5%', {'business_rules':['Discount 10%']})['unsupported_numeric_literals'] == ['10%']


def test_empty():
    assert not deterministic_checks('Add to cart', {})['functional_coverage_signal']


def test_consistency():
    assert score_consistency([{'requirement_quality_score':70},{'requirement_quality_score':50}])['range'] == 20
