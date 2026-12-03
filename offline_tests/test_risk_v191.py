from utils.risk_assessment import build_risks, severity, apply_review

def test_cap_and_latency():
    rows=[{'row_id':'RTM-001','source':'BR-002: Maximum total discount shall not exceed $200 per order.'},{'row_id':'RTM-002','source':'NFR-001: Updated cart total shall be displayed within 2 seconds.'}]
    risks=build_risks(rows)
    assert len(risks)==2
    assert risks[0]['severity']=='High' and risks[1]['severity']=='Medium'
    assert risks[1]['links']=='RTM-002'

def test_dedup_and_review():
    rows=[{'row_id':str(i),'source':'Premium customers receive 5% discount.'} for i in range(2)]
    risks=build_risks(rows)
    assert len(risks)==1 and risks[0]['links']=='0, 1'
    risks[0]['likelihood']=1
    assert apply_review(risks)[0]['severity']=='Low'

def test_thresholds():
    assert severity(3,5)=='High' and severity(2,3)=='Medium' and severity(1,5)=='Low'
