import json
import re
from typing import Dict, Any

from .Schema import JD_SCHEMA
from .prompts.Jd_extractions_prompt import JD_EXTRACCTION_PROMPT
from Job_description.core.llm_client.groq_client import GroqLLMClient
from Job_description.core.guardrails import JdGuardrails


class JdLLMExtractor:
    """
    Uses an LLM to extract structured information from a job description text.
    """
    def __init__(self, llm_client: GroqLLMClient, guardrails: JdGuardrails | None = None):
        self.llm = llm_client
        self.guardrails = guardrails or JdGuardrails()

    async def extract(
            self,
            jd_text: str
    ) -> Dict[str, Any]:
        cleaned_text = self._clean_text(jd_text)
        if not cleaned_text:
            return {"error": "Empty job description text provided."}

        prompt = JD_EXTRACCTION_PROMPT.format(job_text=cleaned_text)
        prompt_messages = [{"role": "user", "content": prompt}]

        raw_response = await self.llm.generate(prompt_messages)

        if self.guardrails.available:
            guardrail_result = await self.guardrails.validate_output(raw_response)
            if guardrail_result.is_valid:
                validated_output = guardrail_result.validated_output
                if isinstance(validated_output, dict):
                    return self._normalize_fields(validated_output)
                if isinstance(validated_output, str):
                    raw_response = validated_output
            else:
                return {
                    "error": "Guardrails validation failed.",
                    "reasons": guardrail_result.reasons,
                    "raw_output": raw_response,
                }

        parsed = self._parse_json(raw_response)
        if "error" in parsed:
            return parsed

        return self._normalize_fields(parsed)

    def _clean_text(self, jd_text: str) -> str:
        return (
            jd_text.replace('\u00b7', '-')
            .replace('\u2022', '-')
            .replace('\u00c2\u00b7', '-')
            .replace('\u00e2\u0080\u00a2', '-')
            .replace('\n\n', '\n')
            .replace('\t', ' ')
            .strip()
        )

    def _parse_json(self, content: str) -> Dict[str, Any]:
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            json_match = re.search(r"\{[\s\S]*\}", content)
            if json_match:
                try:
                    return json.loads(json_match.group(0))
                except json.JSONDecodeError as exc:
                    return {"error": f"Invalid JSON in response: {str(exc)}", "raw_output": content}
            return {"error": "No valid JSON detected in response.", "raw_output": content}

    def _normalize_fields(self, jd_json: Dict[str, Any]) -> Dict[str, Any]:
        normalized = dict(JD_SCHEMA)
        normalized.update(jd_json)
        return normalized
    
    
