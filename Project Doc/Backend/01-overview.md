# Backend Overview

Purpose: explain how the FastAPI backend is organized today and why it follows a Router -> Service -> Database shape.

## Core Backend Shape

The backend is built around a simple layered architecture:

- routers handle HTTP concerns
- services hold business logic
- models define database tables
- schemas define API contracts

```mermaid
flowchart LR
  A["HTTP request"] --> B["Router"]
  B --> C["Service"]
  C --> D["SQLAlchemy models / DB session"]
  D --> C
  C --> B
  B --> E["Pydantic response schema"]
```

## Why This Matters

This separation keeps the code easier to reason about:

- routers stay thin
- logic is reusable
- AI tools can reuse task services safely
- authorization remains consistent across manual and AI-driven actions

## Main Backend Areas

- `routers/` for request handling
- `services/` for domain logic
- `models/` for database tables
- `schemas/` for request/response contracts
- `ai/` for orchestration around the OpenAI-powered assistant
- `db/` for SQLAlchemy base and session setup

## Why This Design?

This is a strong educational architecture because each layer has a clear job. That makes it easier to explain the lifecycle of a request in a tutorial, and it creates a stable base for adding features like AI without breaking core CRUD logic.

## Current Imperfection

Configuration is still partly simplified for learning, such as the hardcoded auth secret in the auth service. The structure is ready for environment-driven configuration, but that move is not fully completed yet.
