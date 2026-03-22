# Project Requirements

Purpose: capture the current project requirements in one place so the product can be understood from both a software engineering and product-thinking perspective. This document separates functional requirements from non-functional requirements and clearly notes where something is already implemented versus where it is still a future improvement target.

## How To Read This Document

- Functional requirements describe what the system should do for users.
- Non-functional requirements describe the quality, constraints, and operational expectations around the system.
- Where useful, each requirement is labeled as:
  - `Implemented`
  - `Partially Implemented`
  - `Future Target`

## Product Scope Summary

TaskFlow AI is a full-stack task management workspace with three major capabilities:

- secure user access with authentication and authorization
- task management through a modern workspace UI
- AI-assisted task operations through natural language

```mermaid
flowchart LR
  A["User"] --> B["Frontend workspace"]
  B --> C["Backend API"]
  C --> D["Task services + database"]
  B --> E["AI assistant panel"]
  E --> C
  C --> F["OpenAI-backed AI orchestration"]
```

## Functional Requirements

### Authentication and Access

1. The system shall allow a new user to register with an email and password.  
Status: `Implemented`

2. The system shall allow an existing user to log in and receive a JWT access token.  
Status: `Implemented`

3. The frontend shall prevent unauthenticated users from using protected workspace areas.  
Status: `Implemented`

4. The system shall allow a user to log out by clearing the client-side token state.  
Status: `Implemented`

5. The system shall reject invalid or expired access tokens for protected backend endpoints.  
Status: `Implemented`

### Task Management

6. The system shall allow an authenticated user to create a task manually from the workspace UI.  
Status: `Implemented`

7. The system shall allow an authenticated user to list their own tasks.  
Status: `Implemented`

8. The system shall allow an authenticated user to update a task they own.  
Status: `Implemented`

9. The system shall allow an authenticated user to delete a task they own.  
Status: `Implemented`

10. The system shall display task information including title, description, status, priority, and task id.  
Status: `Implemented`

11. The system shall visually group tasks in the workspace to improve scanning and follow-through.  
Status: `Implemented`

12. The system shall support filtering tasks in the workspace by status.  
Status: `Implemented`

13. The system shall ensure one user cannot modify another user’s tasks.  
Status: `Implemented`

14. The system shall support due-date-aware task management in the domain model and UI.  
Status: `Future Target`  
Note: the current UI references due-date language visually, but due date is not yet implemented as a full backend-supported task field.

### AI Assistant

15. The system shall allow an authenticated user to send a natural-language message to an AI assistant.  
Status: `Implemented`

16. The AI assistant shall support creating a task from natural language.  
Status: `Implemented`

17. The AI assistant shall support listing tasks using lightweight intent-based filters.  
Status: `Implemented`

18. The AI assistant shall support updating task status through natural language.  
Status: `Implemented`

19. The AI assistant shall resolve task targets using user-scoped identifiers such as task id or title reference.  
Status: `Implemented`

20. The AI assistant shall return a structured result so the frontend can render action feedback consistently.  
Status: `Implemented`

21. The frontend shall update the workspace task board immediately after a successful AI-driven task action.  
Status: `Implemented`

22. The AI assistant shall return a safe not-found or ambiguous result when task matching is uncertain.  
Status: `Implemented`

23. The system shall support richer multi-step conversational memory across several AI turns.  
Status: `Future Target`

24. The AI assistant shall support additional task operations such as editing title/description or deleting tasks by chat.  
Status: `Future Target`

### Documentation and Learning Support

25. The project shall provide architecture documentation for frontend, backend, and AI modules.  
Status: `Implemented`

26. The project shall provide readable logs for AI flow debugging and learning.  
Status: `Implemented`

27. The project shall provide a professional project README for onboarding and portfolio presentation.  
Status: `Implemented`

## Non-Functional Requirements

### Architecture and Maintainability

1. The backend shall follow a layered architecture of Router -> Service -> Database.  
Status: `Implemented`

2. Routers shall remain focused on HTTP concerns and avoid embedding business logic.  
Status: `Implemented`

3. Domain logic shall remain reusable from both normal API routes and AI tools.  
Status: `Implemented`

4. The frontend shall use a modular feature-oriented structure rather than placing all logic in route files.  
Status: `Implemented`

5. The AI feature shall be separated into prompt, provider, orchestrator, schema, and tool concerns for maintainability.  
Status: `Implemented`

6. The codebase shall stay understandable enough for study, explanation, and tutorial-style walkthroughs.  
Status: `Implemented`

### Security and Access Control

7. Protected task operations shall require authentication.  
Status: `Implemented`

8. Task mutations shall respect ownership-based authorization.  
Status: `Implemented`

9. Sensitive configuration such as API keys shall be kept in environment variables instead of hardcoded in public code paths.  
Status: `Partially Implemented`  
Note: OpenAI settings are environment-based, but some auth-related configuration is still simplified and should move fully into config for stronger production readiness.

10. Client-side token handling shall avoid treating expired or malformed tokens as valid sessions.  
Status: `Implemented`

11. The project should eventually use stronger production-grade secret management and deployment hardening.  
Status: `Future Target`

### Reliability and Correctness

12. Backend task operations shall persist data reliably in PostgreSQL.  
Status: `Implemented`

13. Database schema changes shall be managed through Alembic migrations.  
Status: `Implemented`

14. AI action execution shall validate structured model output before mutating domain data.  
Status: `Implemented`

15. The system shall fail safely when AI output is missing required payload fields.  
Status: `Implemented`

16. The system should expand automated test coverage for frontend flows, AI flows, and cross-layer integration.  
Status: `Future Target`

### Usability and Product Experience

17. The workspace shall feel cohesive, with tasks as the main surface and AI as a supporting assistant.  
Status: `Implemented`

18. The UI shall remain readable, modern, and consistent across task management and AI interactions.  
Status: `Implemented`

19. The AI assistant shall provide structured user feedback for create, list, and update outcomes.  
Status: `Implemented`

20. The product should continue improving mobile responsiveness and small-screen comfort.  
Status: `Future Target`

### Observability and Debugging

21. The AI flow shall support configurable logging that can be enabled or disabled through configuration.  
Status: `Implemented`

22. AI logs shall be readable enough to inspect prompts, structured decisions, and execution results.  
Status: `Implemented`

23. Logs shall be written to local files in a development-friendly location and excluded from git.  
Status: `Implemented`

24. The platform should eventually add request correlation ids and more production-style monitoring.  
Status: `Future Target`

### Performance and Scalability

25. The product should keep the AI interaction flow responsive enough for real workspace usage.  
Status: `Partially Implemented`  
Note: the current one-call structured AI design keeps latency reasonable, but no explicit performance budget or async queueing strategy is in place yet.

26. The architecture should remain flexible enough to swap AI providers or grow to more tools later.  
Status: `Implemented`

27. The platform should eventually support stronger scaling patterns for higher traffic or larger workspaces.  
Status: `Future Target`

## Why These Requirements Matter

This project is more than a CRUD exercise. It is meant to demonstrate how product UX, backend architecture, and AI orchestration can work together cleanly. That means the requirements need to describe not only visible features, but also the discipline behind the implementation:

- secure access
- clean layering
- reliable domain rules
- understandable AI integration
- educational clarity

## Requirement Map By Area

```mermaid
flowchart TD
  A["Requirements"] --> B["Functional"]
  A --> C["Non-functional"]
  B --> D["Authentication"]
  B --> E["Task management"]
  B --> F["AI assistant"]
  B --> G["Documentation"]
  C --> H["Architecture"]
  C --> I["Security"]
  C --> J["Reliability"]
  C --> K["Usability"]
  C --> L["Observability"]
  C --> M["Performance"]
```

## Suggested Future Review

As the project evolves, this document should be revisited whenever one of these areas changes:

- new AI tools are added
- task fields expand beyond the current model
- auth or deployment hardening is improved
- test coverage becomes a formal project goal
- the project shifts from learning/demo quality toward production readiness
