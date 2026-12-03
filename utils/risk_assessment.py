"""Deterministic candidate risks, not confirmed defects or empirical probabilities."""
import re
from utils.source_units import strip_id
from utils.rtm import matches

RULES = [
 ('discount_cap', r'(?:maximum|cap|not exceed|limit).*discount|discount.*(?:maximum|cap|not exceed|limit)', 'Discount cap not enforced', 5, 'Test below, at and above the stated cap.'),
 ('premium', r'premium.*discount', 'Incorrect premium discount calculation or eligibility', 5, 'Verify eligible and ineligible customers and calculation basis.'),
 ('invalid_code', r'invalid.*(?:code|promotion)|(?:code|promotion).*invalid', 'Invalid promotion handling fails', 4, 'Verify rejection, error message and unchanged totals.'),
 ('total', r'(?:updated|discounted|order|cart).*total', 'Incorrect updated total', 4, 'Reconcile displayed totals with expected calculations.'),
 ('latency', r'\bwithin\s+\d+(?:\.\d+)?\s*(?:seconds?|ms|milliseconds?|minutes?)\b', 'Response time target missed', 3, 'Measure response time against the stated target under agreed load.'),
 ('event', r'special events?|event promotion', 'Special-event eligibility or timing unclear', 3, 'Clarify event eligibility, dates and boundary behavior.'),
 ('cart', r'add.*(?:shopping )?cart', 'Cart addition fails or creates incorrect contents', 3, 'Verify cart contents and quantity after adding an item.'),
 ('promo', r'appl\w+.*(?:promotional code|discount)', 'Promotion application fails or applies incorrectly', 4, 'Verify valid promotion application and clarify stacking and expiry policies.'),
]
def severity(likelihood, impact):
    if not all(type(v) is int and 1 <= v <= 5 for v in (likelihood, impact)):
        raise ValueError('Scores must be integers from 1 to 5')
    score=likelihood*impact
    return 'High' if score>=15 else 'Medium' if score>=6 else 'Low'

def build_risks(rtm, model_risks=()):
    risks={}
    def add(key, description, impact, mitigation, row=None, origin='Rule candidate', model_severity=''):
        if key not in risks:
            risks[key]={'risk_id':f'RA-{len(risks)+1:03}', 'description':description,'likelihood':3,'impact':impact,'mitigation':mitigation,'origin':origin,'model_severity':model_severity,'links':[], 'review':'Pending'}
        if row and row['row_id'] not in risks[key]['links']: risks[key]['links'].append(row['row_id'])
    for row in rtm:
        source=strip_id(row['source']).lower()
        found=False
        for key,pattern,description,impact,mitigation in RULES:
            if re.search(pattern,source):
                if key=='total' and re.search(RULES[4][1],source): continue
                if key=='promo' and any(re.search(p,source) for _,p,*_ in RULES[:5]): continue
                add(key,description,impact,mitigation,row); found=True
        if not found:
            add('generic:'+row['row_id'],'Required behavior or constraint may not be satisfied: '+strip_id(row['source']),3,'Define measurable checks and verify the stated requirement.',row)
    for risk in model_risks:
        key='model:'+re.sub(r'\W+',' ',risk.description.lower()).strip()
        linked=[r for r in rtm if matches(r['source'],risk.description)]
        for row in linked or [None]: add(key,risk.description,3,risk.mitigation,row,'LLM candidate (lexical links)',risk.severity)
    return [dict(r,score=r['likelihood']*r['impact'],severity=severity(r['likelihood'],r['impact']),links=', '.join(r['links'])) for r in risks.values()]

def apply_review(rows):
    return [dict(r,score=int(r['likelihood'])*int(r['impact']),severity=severity(int(r['likelihood']),int(r['impact']))) for r in rows]
