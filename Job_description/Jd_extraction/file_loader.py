import docx
import PyPDF2
from typing import List
from .models import ParsedJdFile

class JdFileLoader:
    """
    Responsible only for reading Job Description files and extracting
    raw text from the files. It supports both .docx and .pdf formats.
    """
    def parse(self, file_path: str, file_type: str ="pdf") -> ParsedJdFile:
        text = ""

        try: 
            if file_type == "pdf":
                text = self._parse_pdf(file_path)
            
            elif file_type == "docx":
                text = self._parse_docx(file_path)

            elif file_type == "txt":
                with open(file_path, "r", encoding="utf-8") as f:
                    text = f.read()

            else:
                raise ValueError(f"Unsupported file type: {file_type}")
            
        except Exception as e:
            text = f"__READ_ERROR__: {str(e)}"

        return ParsedJdFile(
            text=text.strip()
        )
    
    def _parse_pdf(self, file_path: str):
        text = ""

        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)

            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

        return text
    
    def _parse_docx(self, file_path: str):
        text = ""
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
        return text
