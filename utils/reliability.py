"""Conservative offline evidence checks; not a semantic entailment model."""
import re
from difflib import SequenceMatcher

NUM = re.compile(r'(?<!\w)(?:\$\s*\d[\d,]*(?:\.\d+)?|\d[\d,]*(?:\.\d+)?\s*%|\d[\d,]*(?:\.\d+)?\s+(?:days?|hours?|minutes?|seconds?|years?|months?))', re.I)
def numbers(text):
    return {re.sub(r'[\s,]', '', m.group().lower()) for m in NUM.finditer(text)}

def inspect_reliability(source, analysis):
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+|\n+', source) if s.strip()]
    claims = [(r.requirement_id, r.description) for r in analysis.functional_requirements + analysis.non_functional_requirements]
    claims += [(f'BR-{i+1}', r) for i,r in enumerate(analysis.business_rules)]
    evidence, warnings = [], []
    known = numbers(source)
    for identifier, claim in claims:
        extra = numbers(claim) - known
        if extra: warnings.append(f'{identifier}: unsupported numeric expression(s): {", ".join(sorted(extra))}')
        match = max(sentences, key=lambda s: SequenceMatcher(None, claim.lower(), s.lower()).ratio(), default='')
        exact = bool(claim.strip() and claim.strip().lower() in source.lower())
        evidence.append({'id': identifier, 'claim': claim, 'candidate_source': match, 'status': 'verbatim' if exact else 'manual review'})
    missing = known - numbers(' '.join(c for _,c in claims))
    if missing: warnings.append('Source numeric expressions absent from extracted requirements/rules: '+', '.join(sorted(missing)))
    return {'warnings': warnings, 'evidence': evidence, 'method': 'Numeric and lexical checks only; candidate evidence does not establish entailment.'}
