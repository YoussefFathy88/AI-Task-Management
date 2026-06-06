# Backend Folder Structure

Purpose: make the backend easy to navigate by showing what each folder is responsible for in the current implementation.

## Structure Map

```mermaid
flowchart TD
  A["Backend/app"] --> B["routers"]
  A --> C["services"]
  A --> D["models"]
  A --> E["schemas"]
  A --> F["ai"]
  A --> G["db"]

  B --> B1["auth, tasks, ai, healthy"]
  C --> C1["auth_service, tasks_service"]
  D --> D1["User, Task"]
  E --> E1["auth, user, task DTOs"]
  F --> F1["provider, orchestrator, tools, prompts, schemas"]
  G --> G1["Base + DB session"]
```

## Responsibility By Folder

### `routers/`

These files translate HTTP requests into service calls. They:

- validate incoming requests through schemas
- enforce dependencies such as `get_current_user`
- raise HTTP errors when needed

### `services/`

These files carry the business rules.

- user lookup and authentication
- task creation and ownership-scoped CRUD
- task resolution for AI updates

### `models/`

These are SQLAlchemy table definitions:

- `User`
- `Task`

### `schemas/`

These are the public data contracts between layers and between backend and Frontend.

## Why This Design?

The biggest benefit is that the AI layer does not need to reach directly into routers or duplicate database logic. It can stay thin and call the same task service used by standard CRUD routes.
