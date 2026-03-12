from dataclasses import dataclass
from typing import Dict, List, Optional

@dataclass
class ParsedJdFile:
    text: str
    is_scanned_pdf: Optional[bool] = None
    