"""
agents/agent_creator.py
-----------------------
Sub-Agent 1: Reads user request, produces full CXAgentConfig via Groq.
"""

import json
import re

from groq import Groq
import config.settings as settings
from agents.models import CXAgentConfig, ConversationStep, VoiceConfig


SYSTEM_PROMPT = """
You are a senior Conversational AI Designer for voice CX phone agents.

Read the user's request and return a complete agent configuration as JSON.

RULES:
1. Output ONLY a raw JSON object — no markdown, no backticks, no explanation.
2. Required keys:
   - "agent_id"                  : "agent_" + short_slug  e.g. "agent_appointment_booking"
   - "agent_name"                : display name
   - "use_case"                  : one sentence
   - "industry"                  : "healthcare" / "retail" / "finance" / "general"
   - "system_prompt"             : full system prompt 200+ words with persona, goal,
                                   tone, escalation rule, data collection instructions
   - "voice"                     : {"name":"Aria","gender":"female","tone":"friendly",
                                    "language":"en-US","speaking_rate":1.0,"engine":"neural"}
   - "conversation_flow"         : array of steps (see below)
   - "escalation_phrase"         : handoff message
   - "max_call_duration_seconds" : integer e.g. 300
   - "fallback_message"          : message when not understood

3. Each step in conversation_flow:
   {"step_id":"step_1_greeting","intent":"...","agent_says":"...","collects":null,"function_call":null,"next_step":"step_2_name"}

4. Output ONLY the JSON. Nothing else.
"""


class AgentCreatorAgent:
    def __init__(self):
        settings.validate()
        self.client = Groq(api_key=settings.GROQ_API_KEY)

    def create_agent(self, user_request: str) -> CXAgentConfig:
        raw = self._call_llm(user_request)
        return self._parse(raw)

    def _call_llm(self, user_request: str) -> str:
        resp = self.client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": "Create a CX agent for: " + user_request},
            ],
            temperature=0.3,
            max_tokens=3000,
        )
        return resp.choices[0].message.content.strip()

    def _parse(self, raw: str) -> CXAgentConfig:
        cleaned = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()
        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if match:
                data = json.loads(match.group())
            else:
                raise ValueError("Could not parse agent JSON from LLM response.")

        # Build VoiceConfig
        v = data.get("voice", {})
        voice = VoiceConfig(
            name=v.get("name", "Aria"),
            gender=v.get("gender", "female"),
            tone=v.get("tone", "friendly and professional"),
            language=v.get("language", "en-US"),
            speaking_rate=float(v.get("speaking_rate", 1.0)),
            engine=v.get("engine", "neural"),
        )

        # Build ConversationSteps
        steps = []
        for s in data.get("conversation_flow", []):
            steps.append(ConversationStep(
                step_id=s.get("step_id", ""),
                intent=s.get("intent", ""),
                agent_says=s.get("agent_says", ""),
                collects=s.get("collects"),
                function_call=s.get("function_call"),
                next_step=s.get("next_step"),
            ))

        return CXAgentConfig(
            agent_id=data.get("agent_id", "agent_001"),
            agent_name=data.get("agent_name", "CX Agent"),
            use_case=data.get("use_case", ""),
            industry=data.get("industry", "general"),
            system_prompt=data.get("system_prompt", ""),
            voice=voice,
            conversation_flow=steps,
            functions=[],
            escalation_phrase=data.get("escalation_phrase", "Let me connect you with a human agent."),
            max_call_duration_seconds=int(data.get("max_call_duration_seconds", 300)),
            fallback_message=data.get("fallback_message", "I'm sorry, could you repeat that?"),
        )
