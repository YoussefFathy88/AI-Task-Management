# Authentication and Authorization Flow

Purpose: explain how JWT authentication and ownership-based authorization work together in the current backend.

## Authentication

Authentication answers: who is the user?

The backend issues a JWT during login, then reads that token on protected routes.

```mermaid
sequenceDiagram
  participant U as User
  participant A as /auth/login
  participant S as auth_service
  participant J as JWT token
  participant P as Protected route

  U->>A: email + password
  A->>S: authenticate_user()
  S-->>A: valid user
  A->>S: create_access_token()
  A-->>U: bearer token
  U->>P: Authorization: Bearer token
  P->>S: get_current_user()
  S-->>P: current user
```

## Authorization

Authorization answers: is this user allowed to act on this task?

For task routes, the backend checks ownership by always querying tasks through the current user’s id.

```mermaid
flowchart TD
  A["Authenticated request"] --> B["Router gets current_user"]
  B --> C["tasks_service.get_task_for_owner(...)"]
  C --> D{"Task belongs to user?"}
  D -->|Yes| E["Allow update / delete / read"]
  D -->|No| F["Return 404"]
```

## Why Return 404?

Returning “not found” instead of exposing another user’s task is a privacy-preserving pattern. The system does not leak that the task exists for someone else.

## Why This Design?

- authentication stays reusable through a shared dependency
- ownership checks are centralized in the task service layer
- AI actions inherit the same protection because they also call task services

## Current Imperfection

The auth secret is currently hardcoded in the service. That is acceptable for learning structure, but should move fully into environment configuration for stronger deployment hygiene.
