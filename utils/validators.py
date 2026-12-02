
from utils.exceptions import InputValidationError


MIN_REQUIREMENT_LENGTH = 10

MAX_REQUIREMENT_LENGTH = 20000


def validate_requirement(requirement):

    if not isinstance(requirement, str):

        raise InputValidationError(
            "Requirement must be a string."
        )

    requirement = requirement.strip()

    if not requirement:

        raise InputValidationError(
            "Requirement cannot be empty."
        )

    if len(requirement) < MIN_REQUIREMENT_LENGTH:

        raise InputValidationError(
            "Requirement must contain at least "
            f"{MIN_REQUIREMENT_LENGTH} characters."
        )

    if len(requirement) > MAX_REQUIREMENT_LENGTH:

        raise InputValidationError(
            "Requirement cannot exceed "
            f"{MAX_REQUIREMENT_LENGTH} characters."
        )

    if "\x00" in requirement:

        raise InputValidationError(
            "Requirement contains invalid characters."
        )

    return requirement
