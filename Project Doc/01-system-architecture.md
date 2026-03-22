# System Architecture

Purpose: illustrate the full TaskFlow AI system as one connected product so it is easy to understand how the frontend, backend, database, and AI layers work together.

## Full System View

The system is organized as a full-stack workspace with three major runtime zones:

- the user-facing frontend
- the backend API and domain logic
- the persistence and AI provider layer

The frontend is the product surface, the backend is the control layer, and PostgreSQL plus OpenAI act as supporting infrastructure.

```mermaid
flowchart LR
  U["User"]

  subgraph FE["Frontend - Next.js Workspace"]
    FE1["Auth Pages\nLogin / Register"]
    FE2["Protected Workspace"]
    FE3["Task Board + Quick Create"]
    FE4["AI Assistant Widget"]
    FE5["Frontend Services\napi-client / auth-api / tasks-api / ai-api"]
  end

  subgraph BE["Backend - FastAPI"]
    BE1["Routers\n/auth\n/tasks\n/ai"]
    BE2["Services\nauth_service\ntasks_service"]
    BE3["Schemas\nrequest / response contracts"]
    subgraph AIM["AI Module"]
      AI1["orchestrator"]
      AI2["prompt builder"]
      AI3["provider"]
      AI4["tools"]
      AI5["AI schemas"]
    end
    BE4["Models\nUser / Task"]
    BE5["DB Session"]
  end

  subgraph INFRA["Infrastructure"]
    DB["PostgreSQL"]
    AL["Alembic Migrations"]
    OAI["OpenAI API"]
    LOG["AI Log File"]
  end

  U --> FE1
  U --> FE2
  FE2 --> FE3
  FE2 --> FE4
  FE1 --> FE5
  FE3 --> FE5
  FE4 --> FE5

  FE5 --> BE1
  BE1 --> BE2
  BE1 --> BE3
  BE2 --> BE4
  BE2 --> BE5
  BE5 --> DB
  AL --> DB

  BE1 --> AI1
  AI1 --> AI2
  AI1 --> AI3
  AI3 --> OAI
  OAI --> AI3
  AI1 --> AI4
  AI4 --> BE2
  AI1 --> AI5
  AI1 --> LOG
```

## How To Read The Diagram

### 1. Frontend

The frontend is where the user experiences the product:

- authentication pages handle entry into the system
- the protected workspace holds the task board and quick-create flow
- the AI widget sits on top of the same workspace instead of being a disconnected page
- frontend services isolate HTTP calls away from UI components

### 2. Backend

The backend is the system coordinator:

- routers receive HTTP requests
- services handle business rules
- schemas validate request and response shapes
- models and DB session connect the domain logic to PostgreSQL

### 3. AI Module

The AI module is intentionally separated inside the backend:

- the orchestrator coordinates the AI request lifecycle
- the prompt builder creates structured task-aware context
- the provider calls OpenAI with prompt text plus output schema
- the tools layer converts AI decisions into safe domain actions
- AI schemas define the expected structured decision format

### 4. Infrastructure

The infrastructure supports the application but does not define the business logic:

- PostgreSQL stores users and tasks
- Alembic manages schema evolution
- OpenAI provides the model reasoning used by the AI assistant
- AI log files make the AI flow inspectable for debugging and learning

## Why This Design Works Well

- It keeps the frontend focused on product experience rather than backend rules.
- It keeps the backend layered and teachable.
- It lets the AI feature reuse the same domain services as normal CRUD routes.
- It avoids mixing LLM logic directly into HTTP routes.
- It makes the system easier to explain in interviews, tutorials, and architecture walkthroughs.

## Current Limitation To Be Aware Of

The current system is intentionally optimized for clarity and learning. That means it is cleaner than many prototypes, but it still leaves room for future production upgrades such as:

- stronger secret/config management
- fuller automated test coverage
- richer observability beyond local AI log files
- more advanced AI memory and multi-step workflows
