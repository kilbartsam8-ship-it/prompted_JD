from typing import Dict, List, Any
from .Schema import JD_SCHEMA

class MissingFieldDetector:
    """
    Determines missing fields based on the extracted JSON with the excepted schema.
    """
    @staticmethod
    def detect_missing_fields(jd_json: Dict[str, Any]) -> List[str]:
        missing = []

        for field, default in JD_SCHEMA.items():
            value = jd_json.get(field)

            if value is None:
                missing.append(field)
            elif isinstance(value, str) and value.strip() == "":
                missing.append(field)
            elif isinstance(value, list) and len(value) == 0:
                missing.append(field)
            elif isinstance(value, dict) and len(value) == 0:
                missing.append(field)

        return missing
    