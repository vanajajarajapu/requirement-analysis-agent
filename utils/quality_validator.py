"""Non-blocking coverage heuristics, not a semantic accuracy judge."""
def quality_warnings(analysis):
    warnings = []
    if not analysis.functional_requirements and not analysis.non_functional_requirements:
        warnings.append('No explicit requirements extracted; review input scope.')
    if not analysis.acceptance_criteria:
        warnings.append('No acceptance criteria; review testability.')
    if not any((analysis.missing_requirements, analysis.ambiguities,
                analysis.clarification_questions, analysis.testability_issues)):
        warnings.append('No gaps or questions identified; manually review completeness.')
    if not any((analysis.risks, analysis.edge_cases, analysis.negative_scenarios)):
        warnings.append('No risks or negative/edge scenarios identified; manually review coverage.')
    return warnings
