# AI Module Overview

Purpose: explain how the AI feature is implemented today and why it is separated from both the router layer and the core task domain service.

## The Core AI Idea

The AI module is not a chatbot glued into a route. It is a small orchestration layer that converts user language into structured task actions.

```mermaid
flowchart LR
  A["Frontend message"] --> B["/ai/chat router"]
  B --> C["orchestrator"]
  C --> D["prompt builder"]
  C --> E["OpenAI provider"]
  E --> F["structured decision"]
  C --> G["tools"]
  G --> H["tasks_service"]
  H --> G
  G --> C
  C --> B
  B --> A
```

## Why It Is Separated

If the router talked directly to OpenAI and directly to the database, the feature would become hard to reason about very quickly. Instead:

- the router stays HTTP-only
- the orchestrator coordinates the AI flow
- the provider isolates the model call
- the tools map AI output onto task-domain actions

## Why This Design?

- clearer debugging
- easier prompt iteration
- easier provider swapping later
- safer reuse of task ownership rules

## Current Imperfection

The AI feature is already structured, but it is still single-turn and action-oriented. If later the product needs richer conversational memory, a conversation state layer would need to be introduced deliberately rather than bolted on.
