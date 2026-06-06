# Frontend-Backend AI Integration

Purpose: explain how the AI assistant becomes a real workspace feature instead of a disconnected chat demo.

## The Integration Loop

```mermaid
sequenceDiagram
  participant FE as AI widget
  participant API as ai-api
  participant BE as /ai/chat backend
  participant WS as WorkspaceProvider
  participant TB as Task board

  FE->>API: sendAiMessage(message)
  API->>BE: POST /ai/chat
  BE-->>API: AiChatResponse
  API-->>FE: assistant_message + result
  FE->>WS: applyAiResult(result)
  WS->>TB: refreshTasks()
  TB-->>FE: board reflects latest state
```

## Why The Structured Result Matters

The Frontend does not rely only on conversational text. It receives:

- `assistant_message`
- `result.action`
- `result.status`
- `created_task` or `updated_task`
- candidate `tasks` when listing or ambiguity happens

That is why the UI can:

- show a clear success card
- preview affected tasks
- refresh the workspace intelligently

## Why This Design Is Better For Scaling

- Frontend UI can stay stable even if prompts evolve
- AI actions remain inspectable
- backend can change providers later without rewriting the workspace

## Honest Note

The current integration is already strong for a learning project, but there is still room to grow:

- persistent chat history
- richer result cards
- confirmation UX for ambiguous or risky actions

Those would be natural next steps without changing the overall architecture.
