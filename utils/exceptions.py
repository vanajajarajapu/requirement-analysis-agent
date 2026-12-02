
class QAAgentException(Exception):
    """Base exception for QA agents."""
    pass


class InputValidationError(QAAgentException):
    """Invalid business requirement input."""
    pass


class ConfigurationError(QAAgentException):
    """Invalid application configuration."""
    pass


class ProviderError(QAAgentException):
    """Permanent or unexpected provider failure."""
    pass


class TransientProviderError(ProviderError):
    """Temporary provider failure eligible for retry."""
    pass


class ProviderTimeoutError(TransientProviderError):
    """Provider request timed out."""
    pass


class ResponseValidationError(QAAgentException):
    """Invalid JSON or structured response."""
    pass


class ReportGenerationError(QAAgentException):
    """Failure while generating a report."""
    pass
