
from pydantic import BaseModel, Field
from typing import Literal


class Requirement(BaseModel):
    requirement_id: str
    description: str
    priority: Literal["High", "Medium", "Low"]
    testable: bool


class Ambiguity(BaseModel):
    description: str
    clarification_question: str


class Risk(BaseModel):
    description: str
    severity: Literal["High", "Medium", "Low"]
    mitigation: str


class AcceptanceCriterion(BaseModel):
    criterion_id: str
    given: str
    when: str
    then: str


class RequirementAnalysis(BaseModel):

    requirement_summary: str

    functional_requirements: list[Requirement]

    non_functional_requirements: list[Requirement]

    business_rules: list[str]

    missing_requirements: list[str]

    ambiguities: list[Ambiguity]

    assumptions: list[str]

    dependencies: list[str]

    acceptance_criteria: list[AcceptanceCriterion]

    edge_cases: list[str]

    negative_scenarios: list[str]

    risks: list[Risk]

    testability_issues: list[str]

    clarification_questions: list[str]

    requirement_quality_score: int = Field(
        ge=0,
        le=100,
        description="Estimated requirement quality score"
    )

    overall_recommendation: str
