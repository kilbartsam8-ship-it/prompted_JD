import json
import re
from typing import List, Dict
from langchain_core.messages import HumanMessage, SystemMessage
import sys
import os

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PROJECT_ROOT)


class JdLLMExtractor:
    """
    Uses an LLM to extract structured information from a job description text.
    """
    def __init__(self, llm_client: LLMClient):
