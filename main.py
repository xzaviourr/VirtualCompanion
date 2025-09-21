import keyboard
from dotenv import load_dotenv
load_dotenv()
import threading
from langchain.schema import HumanMessage

from src.utils.voice_input import VoiceInput
from src.agents.controller_agent import ControllerAgent
from src.utils.utilities import get_app_config
from src.utils.display import display_agent_message

from src.models.agent_config import AgentConfig
from src.models.agent_state import AgentState
from src.models.agent_status import AgentStatus

from src.memory.memory_manager import MemoryManager

memory_manager = MemoryManager()

controller_agent = ControllerAgent(
    agent_config=AgentConfig(
        name="Jarvis", 
        description="A personal AI assistant that interacts directly with the user.", 
        capabilities=["task_redirection", "user_interaction"]),
    memory=memory_manager)

agent_state = AgentState(
    messages=[],
    agent_memory={},
    agent_status=AgentStatus.IDLE,
    thread_id=str(threading.current_thread().ident))

def trigger_voice_agent_execution():
    global controller_agent, agent_state
    user_input = VoiceInput().listen()
    
    if user_input:
        agent_state['messages'].append(HumanMessage(content=user_input))
        agent_state['thread_id'] = str(threading.current_thread().ident)
        agent_state = controller_agent.run(agent_state)

def trigger_chat_agent_execution():
    global controller_agent, agent_state
    user_input = input("User: ")
    
    if user_input:
        agent_state['messages'].append(HumanMessage(content=user_input))
        agent_state['thread_id'] = str(threading.current_thread().ident)
        agent_state = controller_agent.run(agent_state)

if __name__ == "__main__":
    display_agent_message("Module ready and listening for hotkey...")
    keyboard.add_hotkey(get_app_config("ControllerAgent.StartChatHotKey"), trigger_chat_agent_execution)
    keyboard.add_hotkey(get_app_config("ControllerAgent.StartVoiceHotKey"), trigger_voice_agent_execution)
    keyboard.wait(get_app_config("ControllerAgent.StopHotKey"))