"""
agents/function_creator.py
--------------------------
Sub-Agent 2: Reads user request, produces API function definitions via Groq.
"""

import json
import re
from typing import List

from groq import Groq
import config.settings as settings
from agents.models import FunctionDefinition


SYSTEM_PROMPT = """
You are an expert API architect for voice CX phone systems.

Read the user's description and produce a JSON array of function definitions.

RULES:
1. Output ONLY a raw JSON array — no markdown, no backticks, no explanation.
2. Each item must have:
   - "name"          : snake_case string, e.g. "get_appointment_slots"
   - "description"   : one sentence
   - "parameters"    : object — each key is a param name, value has "type","description","required"
   - "endpoint"      : REST path e.g. "/api/v1/slots"
   - "method"        : "GET" or "POST"
   - "mock_response" : sample JSON response object

Example output:
[
  {
    "name": "get_appointment_slots",
    "description": "Fetch available slots for a given date.",
    "parameters": {
      "date": {"type": "string", "description": "Date YYYY-MM-DD", "required": true}
    },
    "endpoint": "/api/v1/appointments/slots",
    "method": "GET",
    "mock_response": {"slots": ["10:00 AM", "2:00 PM"], "date": "2024-12-15"}
  }
]
"""


class FunctionCreatorAgent:
    def __init__(self):
        settings.validate()
        self.client = Groq(api_key=settings.GROQ_API_KEY)

    def create_functions(self, user_request: str) -> List[FunctionDefinition]:
        raw = self._call_llm(user_request)
        return self._parse(raw)

    def _call_llm(self, user_request: str) -> str:
        resp = self.client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": "Generate functions for: " + user_request},
            ],
            temperature=0.2,
            max_tokens=2048,
        )
        return resp.choices[0].message.content.strip()

    def _parse(self, raw: str) -> List[FunctionDefinition]:
        cleaned = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()
        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            # Try to extract JSON array from response
            match = re.search(r"\[.*\]", cleaned, re.DOTALL)
            if match:
                data = json.loads(match.group())
            else:
                return []

        functions = []
        for item in data:
            if not isinstance(item, dict):
                continue
            fn = FunctionDefinition(
                name=item.get("name", ""),
                description=item.get("description", ""),
                parameters=item.get("parameters", {}),
                endpoint=item.get("endpoint"),
                method=item.get("method", "POST"),
                mock_response=item.get("mock_response"),
            )
            functions.append(fn)
        return functions
