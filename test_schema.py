
from schemas.requirement_schema import RequirementAnalysis

sample_data = {
    "requirement_summary":
        "Customer can apply a promotional code during checkout.",

    "functional_requirements": [
        {
            "requirement_id": "FR-001",
            "description": "Customer can enter a promotional code.",
            "priority": "High",
            "testable": True
        },
        {
            "requirement_id": "FR-002",
            "description": "System calculates the discounted price.",
            "priority": "High",
            "testable": True
        }
    ],

    "non_functional_requirements": [],

    "business_rules": [
        "Only eligible promotional codes should be accepted."
    ],

    "missing_requirements": [
        "Expired promotional code behavior",
        "Maximum discount limit",
        "Promotion eligibility rules"
    ],

    "ambiguities": [
        {
            "description": "Multiple promotion handling is unclear.",
            "clarification_question":
                "Can customers apply multiple promotional codes?"
        }
    ],

    "assumptions": [
        "Customer has an active shopping cart."
    ],

    "dependencies": [
        "Promotion validation service",
        "Pricing service"
    ],

    "acceptance_criteria": [
        {
            "criterion_id": "AC-001",
            "given": "Customer has an eligible product in the cart",
            "when": "Customer applies a valid promotional code",
            "then": "System displays the discounted cart total"
        }
    ],

    "edge_cases": [
        "Promotion expires during checkout",
        "Discount exceeds product price"
    ],

    "negative_scenarios": [
        "Invalid promotional code",
        "Expired promotional code"
    ],

    "risks": [
        {
            "description": "Incorrect discount calculation",
            "severity": "High",
            "mitigation": "Validate discount and pricing calculations"
        }
    ],

    "testability_issues": [
        "Expected behavior for expired promotions is undefined."
    ],

    "clarification_questions": [
        "Can promotions be combined?",
        "What is the maximum allowed discount?"
    ],

    "requirement_quality_score": 65,

    "overall_recommendation":
        "Clarify promotion rules before finalizing test cases."
}

analysis = RequirementAnalysis(**sample_data)

print("Schema validation successful!")
print(analysis.model_dump_json(indent=4))
