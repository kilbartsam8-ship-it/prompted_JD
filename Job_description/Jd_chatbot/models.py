from dataclasses import dataclass
from typing import Any, Dict, List

@dataclass
class JdData:
    data: Dict[str, Any]

@dataclass
class ChatState:
    user_id: str
    Jd_data: JdData
    pending_fields: List[str]
    current_field: str | None = None
    completed: bool = False
    