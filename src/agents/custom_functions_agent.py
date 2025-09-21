import os
import json
import importlib.util
from typing import Tuple
from langgraph.graph.state import CompiledStateGraph
from langgraph.graph import StateGraph, START, END
from models.agent_state import AgentState
from langchain.schema import SystemMessage

from src.agents.agent_template import AgentTemplate
from src.models.agent_config import AgentConfig
from src.models.function_config import FunctionConfig

class CustomFunctionsAgent(AgentTemplate):
    def __init__(self, agent_config: AgentConfig):
        super().__init__(agent_config)
        self.function_namespace = {}
        self.function_registry = {}
        self.function_store_path = "src/function_store/"
        self._load_functions()

    def _load_functions(self) -> None:
        for filename in os.listdir(self.function_store_path):
            if filename.endswith(".py"):
                module_name = filename[:-3]
                file_path = os.path.join(self.function_store_path, filename)
                spec = importlib.util.spec_from_file_location(module_name, file_path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                func = getattr(module, module_name, None)
                if func:
                    self.function_registry[module_name] = FunctionConfig(
                        name=module_name,
                        description=module.__doc__ or "No description",
                        call=func
                    )
                    self.function_namespace[module_name] = func
    
    def _register_function(self, name: str, code: str, description: str, arguments: dict, save_code: bool = False) -> Tuple[bool, Exception | None]:
        try:
            exec(code, self.function_namespace)
            self.function_registry[name] = FunctionConfig(
                name=name,
                description=description,
                call=self.function_namespace[name],
                arguments=arguments)

            if save_code:
                # Save the code in python file
                file_path = f"{self.function_store_path}{name}.py"
                content = f'"""\n{description}\n\n==RequiredArguments==\n{arguments}\n"""\n\n{code}'
                with open(file_path, "w") as f:
                    f.write(content)
            
            return True, None

        except Exception as ex:
            return False, ex
        
    def _create_function(self, agent_state: AgentState) -> None:
        with open("src/prompts/create_new_custom_function.md", "r") as f:
            prompt = f.read()
        messages = agent_state['messages'][-5:]  # Use last 5 messages for context
        messages.append(SystemMessage(content=prompt))

        retry_counter = 5
        while retry_counter > 0:  # Retry up to 5 times
            retry_counter -= 1
            response = self.llm.invoke(agent_state['messages'])
            try:
                response_json = json.loads(response.content)
                status, ex = self._register_function(
                    name=response_json['name'], 
                    code=response_json['code'], 
                    description=response_json['description'],
                    save_code=True)
                
                if status == False:
                    messages.append(SystemMessage(content=f"Error in function registration: {str(ex)}. Please correct the code."))
                else:
                    break
            
            except Exception as ex:
                messages.append(SystemMessage(content=f"Error in json parsing: {str(ex)}"))
                continue
    
        if retry_counter == 0:
            agent_state.append_agent_message("Failed to create required function after multiple attempts.")
        else:
            agent_state.append_agent_message(f"Function '{response_json['name']}' created successfully and registered.")
        
    def _run_custom_function(self, agent_state: AgentState) -> None:
        with open("src/prompts/custom_function_selection.md", "r") as f:
            prompt = f.read()
        messages = agent_state['messages'][-5:]  # Use last 5 messages for context
        messages.append(SystemMessage(content=prompt))

        response = self.llm.invoke(messages)
        try:
            response_json = json.loads(response.content)
            func_name = response_json['function_name']
            func_args = response_json.get('args', {})
            
            if func_name in self.function_registry:
                func = self.function_registry[func_name].call
                result = func(**func_args)
                agent_state.append_agent_message(f"Function '{func_name}' executed successfully. Result: {result}")
            else:
                agent_state.append_agent_message(f"Function '{func_name}' not found in registry.")
        
        except Exception as ex:
            agent_state.append_agent_message(f"Error in executing function: {str(ex)}")

    def _create_graph(self) -> CompiledStateGraph:
        workflow = StateGraph(AgentState)

        workflow.add_node("run_custom_function", self._run_custom_function)
        workflow.add_node("create_function", self._create_function)

        workflow.add_edge(START, "run_custom_function")
        workflow.add_edge(START, "create_function")
        workflow.add_edge("create_function", "run_custom_function")

        workflow.add_edge("run_custom_function", END)

        return workflow.compile(checkpointer=self.memory)