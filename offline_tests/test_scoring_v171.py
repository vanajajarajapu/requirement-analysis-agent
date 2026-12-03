from utils.scoring import source_score

def test_repeatable():
    s='Customers shall add devices. Premium customers receive 5% discount.'
    assert source_score(s)==source_score(s)

def test_bounds():
    for s in ['', 'Customers shall apply discounts when eligible. Given a cart when valid then apply 5%.']:
        r=source_score(s)
        assert 0<=r['score']<=100
        assert sum(x['points'] for x in r['breakdown'])==r['score']
