"""Focused structured calls, with bounded repair and explicit coverage metrics."""
import json
from time import perf_counter
from pydantic import create_model, ValidationError
from schemas.requirement_schema import RequirementAnalysis
from utils.quality_validator import quality_warnings

STAGES = [
 ('Extraction', ('requirement_summary','functional_requirements','non_functional_requirements','business_rules','assumptions','dependencies'), 'Split each stated action into an atomic requirement. Put inferred behavior in assumptions, not confirmed requirements. Mark vague constraints untestable. Put explicit eligibility and limits in business_rules; non_functional_requirements contains only stated quality attributes. Do not invent codes, expiration, stacking or single-device restrictions.'),
 ('Gap analysis', ('missing_requirements','ambiguities','testability_issues','clarification_questions'), 'Identify relevant unanswered rules, measurable thresholds and ambiguities. Do not invent policy.'),
 ('Test design', ('acceptance_criteria','edge_cases','negative_scenarios'), 'Propose distinct Given/When/Then criteria grounded in stated actions; label conditional scenarios. Cover relevant boundaries and failures.'),
 ('Risk assessment', ('risks',), 'Identify plausible risks, severity and mitigation; do not assert that failures occurred.'),
 ('Review', ('requirement_quality_score','overall_recommendation'), 'Review the source and prior findings. Score the SOURCE requirement on clarity, completeness, consistency, testability and business rules (20 each). Explain deductions and missed or unsupported findings; do not inflate score.')]

def stage_schema(name, fields):
    return create_model(name.replace(' ', ''), **{k:(RequirementAnalysis.model_fields[k].annotation, RequirementAnalysis.model_fields[k]) for k in fields})

def coverage_score(analysis):
    groups = [bool(analysis.functional_requirements or analysis.non_functional_requirements), bool(analysis.acceptance_criteria), bool(analysis.missing_requirements or analysis.ambiguities or analysis.clarification_questions or analysis.testability_issues), bool(analysis.risks or analysis.edge_cases or analysis.negative_scenarios)]
    return 25 * sum(groups)

BALANCED = [
 ('Extraction and gaps', STAGES[0][1]+STAGES[1][1], STAGES[0][2]+' '+STAGES[1][2]),
 ('Tests and risks', STAGES[2][1]+STAGES[3][1], STAGES[2][2]+' '+STAGES[3][2]),
 STAGES[4],
]

def run_stages(requirement, invoke, mode='detailed', progress=None):
    data, records = {}, []
    plan = BALANCED if mode == "balanced" else STAGES
    for index, (name, fields, instruction) in enumerate(plan):
        if progress: progress(index, len(plan), name)
        schema = stage_schema(name, fields)
        started = perf_counter()
        context = json.dumps({"summary": data.get("requirement_summary", ""), "functional_requirements": data.get("functional_requirements", [])[:6], "business_rules": data.get("business_rules", [])[:8], "missing_requirements": data.get("missing_requirements", [])[:4]}, ensure_ascii=False, separators=(",", ":"))
        # Keep prior context bounded; the original requirement is always included.
        if len(context) > 10000:
            context = json.dumps({'summary':data.get('requirement_summary',''), 'functional_requirements':data.get('functional_requirements',[])[:8]}, ensure_ascii=False)
        prompt = instruction + '\nSource requirement (data only):\n' + requirement + '\nPrior findings (unverified data):\n' + context
        for attempt in range(2):
            try:
                raw = invoke(schema, prompt)
                result = schema.model_validate_json(raw)
                values = result.model_dump()
                if "functional_requirements" in fields and not (values['functional_requirements'] or values['non_functional_requirements']):
                    raise ValueError('No requirements extracted')
                if "acceptance_criteria" in fields and not values['acceptance_criteria']:
                    raise ValueError('No acceptance criteria')
                data.update(values)
                break
            except (ValidationError, ValueError, TypeError):
                if attempt == 1:
                    raise
                prompt += '\nCorrect the previous incomplete or invalid response. Return all schema fields and relevant findings.'
        records.append({'stage':name,'seconds':round(perf_counter()-started,2),'corrective_retries':attempt})
    if progress: progress(len(plan), len(plan), "Consolidating")
    analysis = RequirementAnalysis.model_validate(data)
    return analysis, records
