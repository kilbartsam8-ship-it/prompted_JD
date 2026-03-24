from typing import Dict, Any, Optional

from .file_loader import JdFileLoader
from .pdf_validator import PDFValidator
from .llm_extractor import JdLLMExtractor


class JdExtractionService:
    """
    Orchestrates the JD extraction flow using composed components.
    """
    def __init__(
        self,
        file_loader: JdFileLoader,
        llm_extractor: JdLLMExtractor,
        pdf_validator: Optional[PDFValidator] = None,
        min_text_length: int = 50
    ) -> None:
        self.file_loader = file_loader
        self.llm_extractor = llm_extractor
        self.pdf_validator = pdf_validator
        self.min_text_length = min_text_length

    async def extract_from_file(
        self,
        file_path: str,
        file_type: str = "pdf"
    ) -> Dict[str, Any]:
        parsed = self.file_loader.parse(file_path, file_type=file_type)
        raw_text = parsed.text or ""

        if raw_text.startswith("__READ_ERROR__"):
            return {"error": raw_text}

        if len(raw_text.strip()) < self.min_text_length:
            return {
                "error": "Job description text seems too short.",
                "text": raw_text
            }

        is_scanned_pdf = None
        if file_type == "pdf" and self.pdf_validator is not None:
            is_scanned_pdf = self.pdf_validator.is_image_based_pdf(file_path, raw_text)

        extracted = await self.llm_extractor.extract(raw_text)

        return {
            "data": extracted,
            "text": raw_text,
            "is_scanned_pdf": is_scanned_pdf
        }
