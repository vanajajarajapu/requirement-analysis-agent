"""Offline candidate traceability; never equates lexical matches with approval."""
import re
from collections import Counter
from utils.source_units import source_units, strip_id
from utils.reliability import numbers

ID = re.compile(r'^\s*((?:NFR|FR|BR|REQ|US|AC)[- ]?\d+)\b', re.I)
def ident(text, fallback):
    m=ID.match(text)
    return m.group(1).upper().replace(' ','-') if m else fallback

def words(text):
    text=strip_id(text).lower()
    text=re.sub(r'\b(?:applies|applied|applying)\b','apply',text)
    text=re.sub(r'\b(?:adds|added|adding)\b','add',text)
    text=re.sub(r'\b(?:displayed|displays|displaying)\b','display',text)
    return {w.rstrip('s') for w in re.findall(r'[a-z0-9]+',text) if w not in 'a an the to of in on for and or shall must should can be is are customer customers system when given then it their after'.split()}

def matches(requirement, criterion):
    if not numbers(requirement) <= numbers(criterion): return False
    a,b=words(requirement),words(criterion)
    # Do not map positive behavior to invalid-code scenarios solely on shared words.
    if ('invalid' in a) != ('invalid' in b): return False
    return bool(a and len(a&b)/len(a)>=.5 and len(a&b)>=min(2,len(a)))

def build_rtm(source, analysis, sections=()):
    units,excluded=source_units(source)
    source_ac=[(ident(x['source'],f'SAC-{i+1}'),x['source']) for i,x in enumerate(excluded) if x['reason'].startswith('source acceptance')]
    generated=[(a.criterion_id,' '.join([a.given,a.when,a.then])) for a in analysis.acceptance_criteria]
    claims=[(r.requirement_id,r.description) for r in analysis.functional_requirements+analysis.non_functional_requirements]
    claims += [(ident(r,f'BR-{i+1}'),r) for i,r in enumerate(analysis.business_rules)]
    rows=[]
    for i,u in enumerate(units):
        locations=[f"{s['filename']} / {s['location']}" for s in sections if u in s['text']]
        ac=[k for k,t in source_ac if matches(u,t)]
        gen=[k for k,t in generated if matches(u,t)]
        rows.append({'row_id':f'RTM-{i+1:03}', 'requirement_id':ident(u,f'SRC-{i+1:03}'),'source':u,'origin':'; '.join(locations) or 'Input text / location unverified','candidate_requirements':', '.join(k for k,t in claims if matches(u,t)), 'source_ac':', '.join(ac),'generated_ac':', '.join(gen),'candidate_business_rules':', '.join(k for k,t in claims if k.startswith('BR') and matches(u,t)), 'candidate_risks':', '.join(f'RISK-{j+1}' for j,r in enumerate(analysis.risks) if matches(u,r.description)), 'status':'Candidate match' if ac else 'Potential gap','suggested_ac': '' if ac else 'Draft for review: Given applicable preconditions, when the relevant action occurs, then verify: '+strip_id(u), 'review':'Pending'})
    ids=Counter(ident(x,'') for x in source.splitlines() if ID.match(x) and not ident(x,'').startswith('AC'))
    flags=[f'Repeated source ID: {k} ({v} occurrences); review duplicate or conflict.' for k,v in ids.items() if v>1]
    return rows,flags
