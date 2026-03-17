# AI Chat Flow

Purpose: explain the full end-to-end AI chat path from the frontend drawer to the backend result that comes back into the workspace.

## End-to-End Flow

```mermaid
sequenceDiagram
  participant U as User
  participant FE as Frontend AI widget
  participant R as /ai/chat router
  participant O as orchestrator
  participant P as prompt builder
  participant L as OpenAI provider
  participant T as tools
  participant S as tasks_service

  U->>FE: Send message
  FE->>R: POST /ai/chat
  R->>O: handle_ai_chat()
  O->>S: list existing user tasks
  O->>P: build prompt context
  O->>L: get structured decision
  L-->>O: AiDecision
  O->>T: execute_ai_action()
  T->>S: create/list/update task
  S-->>T: domain result
  T-->>O: AiActionResult
  O-->>R: AiChatResponse
  R-->>FE: assistant_message + result
```

## Why This Flow Works Well

It splits the AI path into two separate questions:

1. what should happen?
2. what actually happened?

That separation is why the frontend can render both a conversational assistant message and a structured result block.

## Why This Design?

- the model does not get direct DB access
- domain rules stay in task services
- frontend gets a predictable payload shape

## Current Improvement Area

The current AI experience is intentionally action-first. If later the project needs richer reasoning over longer conversations, a message history strategy will become important.
