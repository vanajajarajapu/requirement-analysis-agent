import json
import os
import time
from .custom_metrics import deterministic_checks


def evaluate(requirement, analysis, judge_model=None, progress=None):
    result = {'checks': deterministic_checks(requirement, analysis), 'metrics': [], 'judge': judge_model, 'elapsed_seconds': 0}
    if not judge_model:
        return result
    start = time.monotonic()
    os.environ.setdefault('DEEPEVAL_TELEMETRY_OPT_OUT', 'YES')
    from deepeval.metrics import GEval, AnswerRelevancyMetric, FaithfulnessMetric
    from deepeval.test_case import LLMTestCase, LLMTestCaseParams
    from .ollama_judge import LocalJudge
    judge = LocalJudge(judge_model)
    confirmed = {k: analysis.get(k, []) for k in ('functional_requirements','non_functional_requirements','business_rules')}
    case = LLMTestCase(input=requirement, actual_output=json.dumps(analysis), retrieval_context=[requirement])
    grounded = LLMTestCase(input=requirement, actual_output=json.dumps(confirmed), retrieval_context=[requirement])
    metrics = [(AnswerRelevancyMetric(model=judge, threshold=.7, async_mode=False), case), (FaithfulnessMetric(model=judge, threshold=.8, async_mode=False), grounded)]
    classification = {k: analysis.get(k, []) for k in ("functional_requirements", "non_functional_requirements", "business_rules", "missing_requirements", "ambiguities")}
    classified = LLMTestCase(input=requirement, actual_output=json.dumps(classification))
    for name, criteria in [('Completeness','Evaluate extraction, not implementation. Compare each explicit source action and constraint against functional requirements and business rules; give partial credit for captured items. Do not require inferred details.'), ('Classification','Evaluate only the provided categories. Functional requirements describe behavior; nonfunctional requirements describe quality attributes; business rules are source constraints; gaps and ambiguities are unresolved. Empty nonfunctional list is valid when none are stated.')]:
        metrics.append((GEval(name=name, criteria=criteria, evaluation_params=[LLMTestCaseParams.INPUT, LLMTestCaseParams.ACTUAL_OUTPUT], model=judge, threshold=.8, async_mode=False), grounded if name == "Completeness" else classified))
    for i, (metric, test_case) in enumerate(metrics):
        if progress: progress(i, len(metrics), f"Evaluating {metric.__name__}")
        try:
            metric.measure(test_case)
            result['metrics'].append({'name': metric.__name__, 'score': metric.score, 'passed': metric.is_successful(), 'reason': metric.reason})
        except Exception as exc:
            result['metrics'].append({'name': type(metric).__name__, 'error': str(exc), 'passed': None})
    result['elapsed_seconds'] = round(time.monotonic()-start, 2)
    return result
