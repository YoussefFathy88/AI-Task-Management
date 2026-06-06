# Frontend Folder Structure

Purpose: show how the Frontend folders map to responsibilities, so the project is easy to navigate and explain later.

## High-Level Structure

```mermaid
flowchart TD
  A["Frontend/src"] --> B["app"]
  A --> C["features"]
  A --> D["components/ui"]
  A --> E["services"]
  A --> F["lib"]
  A --> G["hooks"]
  A --> H["types"]

  B --> B1["route entry points and layouts"]
  C --> C1["auth"]
  C --> C2["tasks"]
  C --> C3["ai"]
  D --> D1["shared visual primitives"]
  E --> E1["backend API wrappers"]
  F --> F1["config, token storage, API client"]
  G --> G1["auth hook"]
  H --> H1["Frontend DTOs"]
```

## Folder Responsibilities

### `app/`

This is the App Router surface. It should stay thin.

- route entry points
- route-level layouts
- very little business logic

### `features/auth/`

Contains the login, register, and protected-shell experience.

- form UI
- redirect behavior
- session-aware shell behavior

### `features/tasks/`

Contains the workspace itself.

- workspace provider and task state
- task board
- task cards
- task form
- workspace composition

### `features/ai/`

Contains the floating assistant widget.

- chat drawer UI
- result rendering
- AI request submission

### `services/`

These files talk to the backend through the shared API client.

- `auth-api.ts`
- `tasks-api.ts`
- `ai-api.ts`

### `lib/`

Infrastructure helpers.

- config
- token storage
- reusable API request function

## Why This Design?

The main benefit is separation by intent rather than by file type alone. When teaching the project, you can explain a feature from top to bottom without jumping through unrelated folders.

## Current Imperfection

The AI chat history currently lives inside the widget component instead of a dedicated state layer. That is acceptable now, but if the product later adds persistent conversations, that state would deserve its own module.
