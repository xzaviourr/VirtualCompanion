import os
from abc import ABC, abstractmethod

from langchain_openai import AzureChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph.state import CompiledStateGraph

from src.models.agent_config import AgentConfig
from src.models.agent_state import AgentState

class AgentTemplate(ABC):
    def __init__(self, agent_config: AgentConfig):
        self.workflow: CompiledStateGraph = None
        self.agent_config = agent_config

        self.llm = AzureChatOpenAI(
            azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key = os.getenv("AZURE_OPENAI_API_KEY"),
            api_version = os.getenv("AZURE_OPENAI_API_VERSION"),
            azure_deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME"),

            name = self.agent_config.name,
            temperature = self.agent_config.temperature,
            max_tokens = self.agent_config.max_tokens,
        )

        self.memory = MemorySaver()

    @abstractmethod
    def _create_graph(self) -> CompiledStateGraph:
        raise NotImplementedError("Subclass Agent should implement this method to create their specific state graph.")
    
    def run(self, state: AgentState):
        if not isinstance(self.workflow, CompiledStateGraph):
            raise TypeError("Agent Workflow is not properly compiled")
        
        return self.workflow.invoke(state, {"configurable": {"thread_id": state["thread_id"]}})