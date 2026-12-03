"""Conservative lexical review. Flags are review candidates, not entailment verdicts."""
import re
from difflib import SequenceMatcher
from utils.source_units import source_units, strip_id
from utils.rtm import matches

STOP=set('a an the to of in on for and or shall must should can be is are receive receives customer customers system'.split())
def tokens(s):
    return {w.rstrip('s') for w in re.findall(r'[a-z0-9]+',strip_id(s).lower()) if w not in STOP}

POLICIES={
 'promotional code':r'\b(?:promo(?:tional)?|coupon|discount) codes?\b',
 'expiration':r'\b(?:expir\w*|validity|valid for|valid period|valid for a specific period)\b',
 'stacking':r'\b(?:stack\w*|combin\w* (?:with )?(?:other )?discounts|non.cumulative)\b',
 'single-device restriction':r'\b(?:single|one|only one) (?:mobile )?device\b',
}
QUALITY=r'\b(?:latency|response time|availability|uptime|throughput|accessibility|encryption|scalability|reliability|performance|usability|security)\b|\b(?:within|under|less than|at most)\s+\d+(?:\.\d+)?\s*(?:ms|milliseconds?|seconds?|minutes?)\b'

def review_accuracy(source, analysis):
    claims=[(r.requirement_id,r.description,'functional') for r in analysis.functional_requirements]
    claims += [(r.requirement_id,r.description,'non-functional') for r in analysis.non_functional_requirements]
    claims += [(f'BR-{i+1}',r,'business rule') for i,r in enumerate(analysis.business_rules)]
    warnings=[]
    for ident,claim,kind in claims+[('Summary',getattr(analysis,'requirement_summary',''),'summary')]:
        for label,pattern in POLICIES.items():
            if re.search(pattern,claim,re.I) and not re.search(pattern,source,re.I):
                warnings.append(f'{ident}: possible unsupported {label}; confirm against source.')
        if kind=='non-functional' and not re.search(QUALITY,claim,re.I):
            warnings.append(f'{ident}: non-functional classification needs review; no recognized quality attribute.')
    rows=[]
    criteria=getattr(analysis,'acceptance_criteria',[])
    ac=[(a.criterion_id,' '.join([a.given,a.when,a.then])) for a in criteria]
    units, excluded = source_units(source)
    def best(unit, items):
        t=tokens(unit)
        if not t or not items: return '',0.0
        return max(((ident,len(t & tokens(claim))/len(t)) for ident,claim in items),key=lambda x:x[1])
    for unit in units:
        ident,score=best(unit,[(i,c) for i,c,_ in claims]); aid,ascore=best(unit,ac)
        # Shared words alone are not semantic proof; use a lower threshold for AC paraphrases.
        candidates=[k for k,t in ac if matches(unit,t)]
        mapped=bool(candidates)
        aid=", ".join(candidates)
        rows.append({'source':unit,'candidate_requirement':ident if score>=.5 else '', 'candidate_acceptance_criterion':aid if mapped else '', 'status':'candidate match' if score>=.5 else 'review possible omission'})
        if score<.5: warnings.append(f'Possible source coverage gap: {unit}')
        if not mapped: warnings.append(f'Possible acceptance criteria gap: {unit}')
    return {'warnings':list(dict.fromkeys(warnings)), 'source_coverage':rows, 'excluded_source':excluded,
            'requirement_matches':sum(bool(r['candidate_requirement']) for r in rows),
            'acceptance_matches':sum(bool(r['candidate_acceptance_criterion']) for r in rows),
            'source_count':len(rows), 'method':'Filtered lexical coverage; candidate matches require human review. Not semantic completeness.'}
