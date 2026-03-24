from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from Job_description.core.guardrails import JdGuardrails

# guard = JdGuardrails()
# result = await guard.validate_output(llm_output)
# if result.is_valid:
#     jd_json = result.validated_output



@dataclass
class GuardrailResult:
    is_valid: bool
    reasons: List[str]
    validated_output: Optional[Any] = None


class JdGuardrails:
    """
    Guardrails wrapper for JD extraction outputs using Guardrails AI if available.
    Falls back to pass-through behavior when the dependency is missing.
    """
    def __init__(self) -> None:
        self._guard_available = False
        self._async_guard = None

        try:
            from guardrails import AsyncGuard
            from Job_description.Jd_extraction.llm_schema import JdExtractionOutput

            self._async_guard = AsyncGuard.for_pydantic(JdExtractionOutput)
            self._guard_available = True
        except Exception:
            self._guard_available = False
            self._async_guard = None

    async def validate_output(self, llm_output: str) -> GuardrailResult:
        if not self._guard_available or self._async_guard is None:
            return GuardrailResult(
                is_valid=False,
                reasons=["Guardrails AI is not installed or failed to initialize."],
                validated_output=llm_output,
            )

        try:
            outcome = await self._async_guard.parse(
                llm_output=llm_output,
                num_reasks=0,
            )
        except Exception as exc:
            return GuardrailResult(
                is_valid=False,
                reasons=[f"Guardrails validation failed: {str(exc)}"],
                validated_output=llm_output,
            )

        if not outcome.validation_passed:
            return GuardrailResult(
                is_valid=False,
                reasons=[str(outcome.error or "Validation failed")],
                validated_output=outcome.validated_output,
            )

        validated = outcome.validated_output
        if hasattr(validated, "model_dump"):
            validated = validated.model_dump()

        return GuardrailResult(
            is_valid=True,
            reasons=[],
            validated_output=validated,
        )

    @property
    def available(self) -> bool:
        return self._guard_available
