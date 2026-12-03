from types import SimpleNamespace as S
from utils.source_units import source_units
from utils.accuracy import review_accuracy
from offline_tests.test_accuracy_v172 import analysis

def test_metadata():
    units, excluded=source_units('Telecom Shopping Cart & Promotions\nBusiness Requirements Document | Sample QA fixture | Version 1.0\n1.\nBusiness objective\nEnable shopping.\n2.\nFunctional requirements\nFR-001: Customers shall add devices.\nBusiness rules\nID | Rule\nBR-001 | Premium customers receive 5%.\nAcceptance criteria\nAC-001: Given a device when added then shown.')
    assert len(units)==2 and len(excluded)==11

def test_performance():
    text='The updated cart total shall be displayed within 2 seconds after a valid promotional code is submitted.'
    result=review_accuracy('NFR-001: '+text,analysis(nfr=[text]))
    assert not any('classification' in w for w in result['warnings'])

def test_plain_story():
    units,_=source_units('As a customer I want to add devices and apply discounts.')
    assert len(units)==2

def test_ac_mapping():
    result=review_accuracy('FR-001: Customers shall add mobile devices to their cart.',analysis(fr=['Add mobile devices to cart'],ac=[S(criterion_id='AC1',given='Available mobile device',when='Customer adds it to cart',then='Device appears in cart')]))
    assert result['acceptance_matches']==1

def test_no_ac_as_requirement():
    result=review_accuracy('FR-001: Add devices.\nAC-001: Given a device when added then shown.',analysis(fr=['Add devices.']))
    assert result['source_count']==1 and result['acceptance_matches']==0
