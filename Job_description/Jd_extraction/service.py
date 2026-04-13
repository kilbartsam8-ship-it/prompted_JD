from typing import Dict, Any

from .file_loader import JdFileLoader
from .llm_extractor import JdLLMExtractor
from .pdf_validator import PDFValidator
from .jd_extraction_service import JdExtractionService as CoreJdExtractionService
from Job_description.core.llm_client.groq_client import GroqLLMClient


class JdExtractionService:
    """
    Public service wrapper used by API layers.
    Provides sensible defaults and a stable method surface.
    """

    def __init__(
        self,
        file_loader: JdFileLoader | None = None,
        llm_extractor: JdLLMExtractor | None = None,
        pdf_validator: PDFValidator | None = None,
        llm_client: object | None = None,
    ) -> None:
        if file_loader is None:
            file_loader = JdFileLoader()

        if llm_extractor is None:
            if llm_client is None:
                llm_client = GroqLLMClient()
            llm_extractor = JdLLMExtractor(llm_client)

        if pdf_validator is None:
            pdf_validator = PDFValidator()

        self._core = CoreJdExtractionService(
            file_loader=file_loader,
            llm_extractor=llm_extractor,
            pdf_validator=pdf_validator,
        )

    async def extract_full(
        self,
        file_path: str,
        file_type: str = "pdf",
    ) -> Dict[str, Any]:
        return await self._core.extract_from_file(file_path, file_type=file_type)

    async def extract_json(
        self,
        file_path: str,
        file_type: str = "pdf",
    ) -> Dict[str, Any]:
        result = await self.extract_full(file_path, file_type=file_type)
        if "error" in result:
            return {"error": result["error"]}
        return result.get("data", {})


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

        result = await service.extract_full(file_path, file_type=file_type)
    except Exception as exc:
        return {"error": f"JD extraction failed: {exc}"}

    if "error" in result:
        return {"error": result["error"]}

    if include_scanned_flag:
        return result

    return result.get("data", {})
