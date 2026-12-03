from evaluations.evaluation_engine import evaluate


def test_offline():
    result = evaluate('Add to cart', {'functional_requirements':[{'description':'Add to cart'}]})
    assert result['checks']['functional_coverage_signal']
    assert result['metrics'] == []
