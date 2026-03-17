# AI Widget Flow

Purpose: explain how the floating assistant behaves as an embedded companion to the workspace rather than a separate destination.

## What The User Experiences

The user stays on the task board and opens the assistant from the bottom-right floating button. The chat drawer sends the message to the backend AI route, receives a structured result, and then asks the workspace state to refresh.

```mermaid
sequenceDiagram
  participant U as User
  participant W as AI Widget
  participant API as ai-api
  participant B as Backend /ai/chat
  participant WS as WorkspaceProvider
  participant T as Task Board

  U->>W: Send natural language request
  W->>API: sendAiMessage()
  API->>B: POST /ai/chat
  B-->>API: assistant_message + result
  API-->>W: structured response
  W->>WS: applyAiResult(result)
  WS->>T: refresh task list
  W-->>U: render chat response + result card
```

## Why The Widget Matters

The assistant is intentionally not a page-first experience. That decision changes the feeling of the product:

- AI supports the workflow instead of replacing it
- the user keeps task context in view
- AI actions feel like workspace actions, not separate experiments

## How Results Are Rendered

The widget shows two layers:

- conversational assistant text
- structured action/result block

That second layer is important educationally because it makes the AI’s action visible and debuggable.

## Why This Design?

- clearer trust boundary between “what the AI said” and “what the system did”
- easier debugging
- easier to teach structured AI interactions

## Current Imperfection

The chat history is session-local in the drawer. If the product later needs saved conversations, message history should move into a shared store or backend persistence layer.
