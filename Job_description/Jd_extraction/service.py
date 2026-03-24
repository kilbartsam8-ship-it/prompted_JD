from typing import Dict, Any

from .file_loader import JdFileLoader
from .llm_extractor import JdLLMExtractor
from .pdf_validator import PDFValidator
from .jd_extraction_service import JdExtractionService
from Job_description.core.llm_client.groq_client import GroqLLMClient


async def extract_jd_json(
    file_path: str,
    file_type: str = "pdf",
    include_scanned_flag: bool = False,
) -> Dict[str, Any]:
    """
    High-level entry point that combines file loading, optional PDF validation,
    and LLM extraction. Returns only the extracted JD JSON by default.
    """
    try:
        service = JdExtractionService(
            file_loader=JdFileLoader(),
            llm_extractor=JdLLMExtractor(GroqLLMClient()),
            pdf_validator=PDFValidator(),
        )

        result = await service.extract_from_file(file_path, file_type=file_type)
    except Exception as exc:
        return {"error": f"JD extraction failed: {exc}"}

    if "error" in result:
        return {"error": result["error"]}

    if include_scanned_flag:
        return result

    return result.get("data", {})
