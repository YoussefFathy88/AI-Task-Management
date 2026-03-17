# AI Folder Structure

Purpose: show how the AI module is split into small responsibilities so it stays maintainable and explainable.

## Structure Map

```mermaid
flowchart TD
  A["app/ai"] --> B["orchestrator.py"]
  A --> C["provider.py"]
  A --> D["tools.py"]
  A --> E["schemas.py"]
  A --> F["prompts/task_assistant_prompt.py"]

  B --> B1["coordinates the flow"]
  C --> C1["calls OpenAI"]
  D --> D1["executes task actions safely"]
  E --> E1["AI request/response contracts"]
  F --> F1["system prompt + prompt builder"]
```

## Responsibility Breakdown

### `orchestrator.py`

Coordinates the flow:

- load current tasks
- build prompt
- ask provider for a structured decision
- execute that decision through tools

### `provider.py`

Wraps the OpenAI SDK call and returns a parsed structured object instead of raw text.

### `tools.py`

Turns structured AI decisions into domain-safe actions such as:

- create task
- list tasks
- update task status

### `schemas.py`

Defines the AI contracts used between the provider, orchestrator, and tool layer.

## Why This Design?

It treats AI as an application subsystem, not a magical string generator. That makes the code more teachable and much safer to evolve.
