import json
import re
from typing import Literal
from langgraph.graph import StateGraph, START, END
from langchain.schema import AIMessage, HumanMessage

from src.utils.utilities import get_app_config
from src.utils.display import display_agent_message
from src.models.agent_config import AgentConfig
from src.models.agent_state import AgentState
from .agent_template import AgentTemplate
from src.memory.memory_manager import MemoryManager

class ControllerAgent(AgentTemplate):
    def __init__(self, agent_config: AgentConfig, memory: MemoryManager = None):
        super().__init__(agent_config)
        self.workflow = self._create_graph()
        self.memory = memory

    def _create_graph(self) -> StateGraph:
        workflow = StateGraph(AgentState)
        workflow.add_node("respond_to_question", self._respond_to_question)
        workflow.add_node("respond_to_task", self._respond_to_task)
        workflow.add_node("respond_to_information", self._respond_to_information)

        workflow.add_conditional_edges(START, self._detect_user_intent, {
            "question": "respond_to_question",
            "task": "respond_to_task",
            "information": "respond_to_information"
        })
        workflow.add_edge("respond_to_question", END)
        workflow.add_edge("respond_to_task", END)
        workflow.add_edge("respond_to_information", END)

        return workflow.compile(checkpointer=self.memory)

    def _detect_user_intent(self, state: AgentState) -> Literal["question", "task", "information"]:
        messages = state["messages"][-1*get_app_config("LLM.ContextWindow"):]
        with open("src/prompts/detect_user_intent.md", "r") as file:
            prompt = file.read()
        messages.append(AIMessage(content=prompt))
        detected_intent = self.llm.invoke(messages)
        return detected_intent.content

    def _respond_to_question(self, state: AgentState) -> AgentState:
        messages = state["messages"][-1*get_app_config("LLM.ContextWindow"):]
        
        # Add context to the user input
        context_query = ""
        for message in messages:
            if isinstance(message, HumanMessage):
                context_query += f"Human: {message.content}\n"
            else:
                context_query += f"AI: {message.content}\n"

        context = self.memory.get_context(context_query, top_k=5)
        messages.append(AIMessage(content=f"Context: \n{context}\nUse this context provided by the user if required."))
        
        response = self.llm.invoke(messages)
        state["messages"].append(AIMessage(content=response.content))
        display_agent_message(response.content)
        return state
    
    def _respond_to_information(self, state: AgentState) -> AgentState:
        messages = state["messages"][-1*get_app_config("LLM.ContextWindow"):]

        with open("src/prompts/process_new_information.md", "r") as file:
            prompt = file.read()
        messages.append(AIMessage(content=prompt))
        
        response = self.llm.invoke(messages)
        match = re.search(r'\{.*\}', response.content, re.DOTALL)
        json_str = match.group(0)
        response_dict = json.loads(json_str)

        self.memory.store_to_memory(response_dict["information"])
        state["messages"].append(AIMessage(content=response_dict["response"]))
        display_agent_message(response_dict["response"])
        return state
    
    def _respond_to_task(self, state: AgentState) -> str:
        return state