from dataclasses import dataclass, field
from typing import List

@dataclass
class AgentConfig:
    name: str
    temperature: float = 0.7
    max_tokens: int = 6400
    description: str = ""
    capabilities: List[str] = field(default_factory=list)