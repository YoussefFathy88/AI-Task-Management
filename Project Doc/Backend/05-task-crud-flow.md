# Task CRUD Flow

Purpose: explain how the backend supports create, read, update, and delete operations while preserving user ownership.

## Create Flow

```mermaid
sequenceDiagram
  participant F as Frontend
  participant R as tasks router
  participant A as get_current_user
  participant S as tasks_service
  participant DB as Database

  F->>R: POST /tasks
  R->>A: resolve current user
  R->>S: create_task(payload, owner_id)
  S->>DB: insert task
  DB-->>S: saved task
  S-->>R: task
  R-->>F: TaskOut
```

## Update Flow

```mermaid
sequenceDiagram
  participant F as Frontend
  participant R as tasks router
  participant S as tasks_service
  participant DB as Database

  F->>R: PATCH /tasks/{id}
  R->>S: get_task_for_owner(id, current_user.id)
  S-->>R: task or None
  R->>S: update_task(task, payload)
  S->>DB: commit changes
  S-->>R: updated task
  R-->>F: TaskOut
```

## Why The Service Layer Matters

The service layer is where task ownership and AI compatibility meet:

- normal CRUD uses it
- AI tool execution uses it
- future automation can use it too

That keeps one domain path instead of several inconsistent ones.

## Current Improvement Area

Task listing already supports status filtering, but richer searching and sorting are still light. That is fine for now because the current product focus is clarity and AI-assisted actions, not advanced query tooling.
