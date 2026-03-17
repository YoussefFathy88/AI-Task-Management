# Request Lifecycle

Purpose: explain what actually happens inside the backend when the frontend sends a request.

## The General Lifecycle

Every request follows the same broad path:

```mermaid
sequenceDiagram
  participant F as Frontend
  participant R as FastAPI Router
  participant S as Service
  participant DB as Database
  participant P as Pydantic Schema

  F->>R: HTTP request
  R->>R: validate payload + dependencies
  R->>S: call service
  S->>DB: query / insert / update / delete
  DB-->>S: ORM objects
  S-->>R: domain result
  R->>P: response serialization
  P-->>F: JSON response
```

## What The Router Adds

Routers are not just pass-through functions. They also handle:

- dependency injection
- request validation
- mapping domain failures to HTTP responses

That keeps services mostly HTTP-agnostic.

## What The Service Adds

The service layer protects consistency. For example:

- tasks are always scoped to the current owner
- user creation always hashes passwords
- AI updates use the same task update logic as normal CRUD

## Why This Design?

This pattern reduces the temptation to bury logic directly inside route handlers. That is especially valuable once the AI feature appears, because AI actions can call domain services instead of inventing a parallel path through the database.
