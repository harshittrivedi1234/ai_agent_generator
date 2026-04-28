

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class ParameterProperty:
    type: str = "string"
    description: str = ""
    required: bool = True
    enum: Optional[List[str]] = None


@dataclass
class FunctionDefinition:
    name: str = ""
    description: str = ""
    parameters: Dict[str, Any] = field(default_factory=dict)
    endpoint: Optional[str] = None
    method: str = "POST"
    mock_response: Optional[Dict[str, Any]] = None


@dataclass
class ConversationStep:
    step_id: str = ""
    intent: str = ""
    agent_says: str = ""
    collects: Optional[List[str]] = None
    function_call: Optional[str] = None
    next_step: Optional[str] = None


@dataclass
class VoiceConfig:
    name: str = "Aria"
    gender: str = "female"
    tone: str = "friendly and professional"
    language: str = "en-US"
    speaking_rate: float = 1.0
    engine: str = "neural"


@dataclass
class CXAgentConfig:
    agent_id: str = ""
    agent_name: str = ""
    use_case: str = ""
    industry: str = "general"
    system_prompt: str = ""
    voice: VoiceConfig = field(default_factory=VoiceConfig)
    conversation_flow: List[ConversationStep] = field(default_factory=list)
    functions: List[FunctionDefinition] = field(default_factory=list)
    escalation_phrase: str = "Let me connect you with a human agent."
    max_call_duration_seconds: int = 300
    fallback_message: str = "I'm sorry, I didn't understand that. Could you please repeat?"

    def to_dict(self) -> dict:
        """Convert to plain dict for JSON saving."""
        import dataclasses
        return dataclasses.asdict(self)
