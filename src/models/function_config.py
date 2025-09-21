from dataclasses import dataclass

@dataclass
class FunctionConfig:
    name: str
    description: str = ""
    call: function = None
    arguments: dict = {}