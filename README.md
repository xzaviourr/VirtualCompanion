# LangGraph Virtual Companion

An experimental local companion that uses LangGraph-style agent orchestration
to interpret user requests, create specialized agents/functions, and retain
conversation context.

## Architecture

- `main.py` starts the controller loop and keyboard-driven interaction.
- `src/agents/controller_agent.py` detects intent and coordinates work.
- `agent_template.py` and `custom_functions_agent.py` define spawned agents and
  generated-function handling.
- `src/models/` contains agent state, status, and configuration models.
- `src/memory/memory_manager.py` manages short- and longer-term context.
- `src/prompts/` contains the orchestration prompts.
- `src/utils/voice_input.py` handles microphone input; `display.py` renders
  terminal output.
- `appsettings.json` configures context length, hotkeys, and voice timing.

## Setup

The project declares Python 3.12, but `pyproject.toml` currently has no runtime
dependencies. Inspect imports and install the required LangGraph/LLM, keyboard,
audio, and display packages in an isolated environment before running:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python main.py
```

Provide model-provider credentials only through local environment variables or
a secret manager.

## Privacy and safety

Voice recordings, conversation history, generated functions, and memory may
contain sensitive information. Review where memory is persisted, obtain consent
before recording others, and never execute generated code without sandboxing
and human approval. Treat prompts and retrieved content as untrusted.

## Status and repository guidance

**Active prototype.** Core orchestration ideas exist, but installation metadata,
tests, persistence boundaries, and safe tool execution need completion. Keep
companion/agent orchestration consolidated here. Before publication, add a
threat model, explicit data-retention controls, dependency declarations,
mock-provider tests, and a non-voice demo that does not require secrets.
