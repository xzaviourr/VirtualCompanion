from typing import TypedDict, List, Dict, Any
from langchain_core.messages import BaseMessage

from src.models.agent_status import AgentStatus

class AgentState(TypedDict):
    messages: List[BaseMessage]
    agent_memory: Dict[str, Any]
    agent_status: AgentStatus
    thread_id: str | None