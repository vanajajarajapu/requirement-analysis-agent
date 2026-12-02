
from langchain_core.output_parsers import PydanticOutputParser

from prompts.requirement_prompt import requirement_prompt

from schemas.requirement_schema import RequirementAnalysis


# Initialize Pydantic output parser
parser = PydanticOutputParser(
    pydantic_object=RequirementAnalysis
)


# Sample business requirement
sample_requirement = """
As a telecom customer,
I want to add a mobile device to my shopping cart
and apply a promotional code,
so that I can purchase the device at a discounted price.
"""


# Inject requirement and output schema into the prompt
formatted_prompt = requirement_prompt.format_messages(
    requirement=sample_requirement,
    format_instructions=parser.get_format_instructions()
)


# Display the generated messages
for message in formatted_prompt:
    print("=" * 70)
    print(f"MESSAGE TYPE: {message.type}")
    print("=" * 70)
    print(message.content)
    print()


# Validate prompt construction
assert len(formatted_prompt) == 2

assert formatted_prompt[0].type == "system"

assert formatted_prompt[1].type == "human"

assert sample_requirement in formatted_prompt[1].content

assert "requirement_quality_score" in formatted_prompt[1].content


print("Prompt validation successful!")
