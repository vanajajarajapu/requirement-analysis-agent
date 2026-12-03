
import json
from providers.base_provider import BaseProvider


class MockLLMProvider(BaseProvider):

    def invoke(self, messages):

        if not messages:
            raise ValueError("Prompt messages cannot be empty.")

        response = {

            "requirement_summary":
                "Sample analysis of a telecom shopping cart "
                "and promotional code requirement.",

            "functional_requirements": [
                {
                    "requirement_id": "FR-001",
                    "description":
                        "Customer can add a mobile device to the cart.",
                    "priority": "High",
                    "testable": True
                },
                {
                    "requirement_id": "FR-002",
                    "description":
                        "Customer can apply a promotional code.",
                    "priority": "High",
                    "testable": True
                },
                {
                    "requirement_id": "FR-003",
                    "description":
                        "System displays the discounted price.",
                    "priority": "High",
                    "testable": True
                }
            ],

            "non_functional_requirements": [],

            "business_rules": [],

            "missing_requirements": [
                "Promotion eligibility rules",
                "Expired promotional code behavior",
                "Maximum discount amount",
                "Out-of-stock device handling",
                "Promotion stacking rules",
                "Performance requirements",
                "Accessibility requirements"
            ],

            "ambiguities": [
                {
                    "description":
                        "Multiple promotion handling is unclear.",
                    "clarification_question":
                        "Can multiple promotional codes be applied?"
                },
                {
                    "description":
                        "Discount eligibility is undefined.",
                    "clarification_question":
                        "Which devices qualify for the promotion?"
                }
            ],

            "assumptions": [
                "Customer has access to a shopping cart."
            ],

            "dependencies": [
                "Unconfirmed: Product catalog service",
                "Unconfirmed: Inventory service",
                "Unconfirmed: Promotion validation service",
                "Unconfirmed: Pricing service"
            ],

            "acceptance_criteria": [
                {
                    "criterion_id": "AC-001",
                    "given":
                        "Customer selects an available mobile device",
                    "when":
                        "Customer adds the device to the cart",
                    "then":
                        "The selected device appears in the cart"
                },
                {
                    "criterion_id": "AC-002",
                    "given":
                        "Customer has an eligible device in the cart",
                    "when":
                        "Customer applies a valid promotional code",
                    "then":
                        "The discounted price is displayed"
                }
            ],

            "edge_cases": [
                "Promotion expires during checkout",
                "Discount equals the product price",
                "Device becomes unavailable during checkout"
            ],

            "negative_scenarios": [
                "Invalid promotional code",
                "Expired promotional code",
                "Ineligible device",
                "Promotion service unavailable"
            ],

            "risks": [
                {
                    "description":
                        "Incorrect discount calculation",
                    "severity": "High",
                    "mitigation":
                        "Confirm pricing rules and validate calculations."
                },
                {
                    "description":
                        "Duplicate promotion application",
                    "severity": "High",
                    "mitigation":
                        "Clarify promotion stacking rules."
                },
                {
                    "description":
                        "Promotion service failure",
                    "severity": "Medium",
                    "mitigation":
                        "Define and test service failure handling."
                }
            ],

            "testability_issues": [
                "Expected behavior for invalid codes is undefined.",
                "Maximum discount threshold is not specified."
            ],

            "clarification_questions": [
                "Can multiple promotions be combined?",
                "What is the maximum discount?",
                "Which devices qualify for promotions?",
                "What happens when a promotion expires?",
                "What error messages should be displayed?",
                "Are there response time requirements?"
            ],

            "requirement_quality_score": 60,

            "overall_recommendation":
                "Sample recommendation: Clarify business rules "
                "and error handling before finalizing test cases."
        }

        return json.dumps(response)
