class JdExtractionError(Exception):
    """Base exception for Jd extraction failures."""


class JdInputError(JdExtractionError):
    """Raised when extraction input is invalid."""


class JdParseError(JdExtractionError):
    """Raised when the Jd file cannot be parsed reliably."""


class JdLLMOutputError(JdExtractionError):
    """Raised when LLM extraction output is invalid."""


class JdSecurityError(JdExtractionError):
    """Raised when guardrail or security checks fail."""
