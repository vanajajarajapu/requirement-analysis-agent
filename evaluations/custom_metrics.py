import json
import re


def deterministic_checks(requirement, analysis):
    confirmed = json.dumps({k: analysis.get(k, []) for k in ('functional_requirements','non_functional_requirements','business_rules')}, ensure_ascii=False)
    # Only explicit percentages and currency amounts; not a general numeric verifier.
    pattern = r'\$\s*\d+(?:\.\d+)?|\d+(?:\.\d+)?\s*%'
    numbers = lambda s: {re.sub(r'\s+', '', x) for x in re.findall(pattern, s)}
    expected, actual = numbers(requirement), numbers(confirmed)
    return {'functional_coverage_signal': bool(analysis.get('functional_requirements')), 'missing_numeric_literals': sorted(expected-actual), 'unsupported_numeric_literals': sorted(actual-expected), 'acceptance_criteria_present': bool(analysis.get('acceptance_criteria'))}


def score_consistency(analyses):
    scores = [a['requirement_quality_score'] for a in analyses]
    return {'scores': scores, 'range': max(scores)-min(scores) if scores else None}
