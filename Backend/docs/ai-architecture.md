# AI Architecture — Tutorial Guide

This document explains how natural language is turned into database operations.
It is meant to be used alongside the code as a presentation reference.

---

## 1. System Overview

A single HTTP request travels through four layers before anything is written to the database.

```mermaid
flowchart TD
    Client["Client\nPOST /ai/chat"]
    Router["FastAPI Router\napp/routers/ai.py"]
    Orchestrator["Orchestrator\napp/ai/orchestrator.py"]
    Provider["AI Provider\napp/ai/provider.py"]
    OpenAI["OpenAI API\nStructured Output"]
    Tools["Tool Executor\napp/ai/tools.py"]
    Service["Task Service\napp/services/tasks_service.py"]
    DB[("PostgreSQL\ntasks table")]

    Client      -->|"{ message }"| Router
    Router      --> Orchestrator
    Orchestrator -->|"build_user_prompt()"| Provider
    Provider    -->|"responses.parse(AiDecision)"| OpenAI
    OpenAI      -->|"AiDecision (JSON)"| Provider
    Provider    --> Orchestrator
    Orchestrator -->|"execute_ai_action(decision)"| Tools
    Tools       --> Service
    Service     <--> DB
    Tools       -->|"AiActionResult"| Orchestrator
    Orchestrator -->|"AiChatResponse"| Router
    Router      --> Client
```

**Key files at a glance:**

| File | Role |
|------|------|
| `routers/ai.py` | HTTP entry point — validates request, handles errors |
| `ai/orchestrator.py` | Pipeline coordinator — calls provider then tools |
| `ai/provider.py` | OpenAI wrapper — sends prompt, gets structured decision |
| `ai/tools.py` | Action dispatcher — runs the right database operation |
| `services/tasks_service.py` | Pure CRUD — no AI, no HTTP |

---

## 2. Structured Output — How the AI Returns Valid Data

The most important concept in this architecture is **Structured Output**.

Instead of asking the model to write free-form text and then trying to parse it,
we pass our `AiDecision` Pydantic schema directly to the API.
OpenAI guarantees the response matches the schema exactly.

```mermaid
sequenceDiagram
    participant App as orchestrator.py
    participant Provider as provider.py
    participant OpenAI as OpenAI API

    App->>Provider: get_decision(user_prompt)
    Provider->>OpenAI: responses.parse(model, input, text_format=AiDecision)
    Note over OpenAI: Model fills the AiDecision schema.<br/>Output is guaranteed to be valid JSON.
    OpenAI-->>Provider: AiDecision object
    Provider-->>App: AiDecision (validated by Pydantic)
```

### Why this matters for a tutorial

| Without Structured Output | With Structured Output |
|---------------------------|------------------------|
| Parse free-form text | Get a typed Python object |
| Fragile regex / string checks | Pydantic validates automatically |
| Model can say anything | Schema acts as a contract |
| Hard to extend | Add a field to the schema |

---

## 3. The AiDecision Object

Every response from the model is one `AiDecision`.
It always contains an `action` and an `assistant_message`.
Only the payload field matching the action is filled in.

```mermaid
classDiagram
    class AiDecision {
        +str assistant_message
        +AiActionType action
        +TaskCreatePayload create_task
        +TaskListFilterPayload list_tasks
        +TaskUpdatePayload update_task
        +TaskDeletePayload delete_task
    }

    class TaskCreatePayload {
        +str title
        +str description
        +str status
        +int priority
    }

    class TaskListFilterPayload {
        +str status
        +int min_priority
        +str title_query
    }

    class TaskUpdatePayload {
        +int task_id
        +str task_title
        +str task_reference
        +str title
        +str description
        +str status
        +int priority
    }

    class TaskDeletePayload {
        +int task_id
        +str task_title
        +str task_reference
    }

    AiDecision --> TaskCreatePayload : create_task
    AiDecision --> TaskListFilterPayload : list_tasks
    AiDecision --> TaskUpdatePayload : update_task
    AiDecision --> TaskDeletePayload : delete_task
```

---

## 4. Action Types — Full CRUD Coverage

The five possible actions map directly to CRUD operations:

```mermaid
flowchart LR
    subgraph actions [Action Types]
        C["create_task\n→ INSERT"]
        R["list_tasks\n→ SELECT"]
        U["update_task\n→ UPDATE"]
        D["delete_task\n→ DELETE"]
        N["none\n→ no DB call"]
    end

    Decision["AiDecision\n.action"] --> C
    Decision --> R
    Decision --> U
    Decision --> D
    Decision --> N
```

### What each action can do

| Action | What the user says | What happens |
|--------|--------------------|--------------|
| `create_task` | "Add a task to fix the login bug, high priority" | New task created in DB |
| `list_tasks` | "Show me all urgent tasks" | SELECT with filters |
| `update_task` | "Mark task #3 as done" | UPDATE status / title / priority |
| `delete_task` | "Delete the login bug task" | DELETE row |
| `none` | "What can you do?" | Chat reply only |

---

## 5. Task Resolution — Finding the Right Task

For `update_task` and `delete_task`, the AI needs to identify *which* task.
The resolution logic supports three identification strategies:

```mermaid
flowchart TD
    Input["AI payload\ntask_id / task_title / task_reference"]

    Input --> IdCheck{"task_id\nprovided?"}
    IdCheck -->|Yes| ExactId["Direct DB lookup by ID\nFastest, unambiguous"]
    ExactId --> Resolved

    IdCheck -->|No| ExactText["Normalised title match\ne.g. 'Fix Login Bug' ≈ 'fix login bug'"]
    ExactText --> OneExact{"Exactly\none match?"}
    OneExact -->|Yes| Resolved["Resolved\n→ execute action"]
    OneExact -->|No, multiple| Ambiguous["Ambiguous\n→ ask user to clarify"]
    OneExact -->|None| Partial["Partial/substring match"]

    Partial --> OnePartial{"Exactly\none match?"}
    OnePartial -->|Yes| Resolved
    OnePartial -->|No, multiple| Ambiguous
    OnePartial -->|None| NotFound["Not found\n→ inform user"]
```

---

## 6. Prompt Design

The prompt is split into two parts — static rules and dynamic context:

```mermaid
flowchart LR
    subgraph prompt [User Prompt sent to OpenAI]
        SP["SYSTEM_PROMPT\n(static rules — sent every call)"]
        UP["build_user_prompt()\n(live task list + user message)"]
    end

    Rules["task_assistant_prompt.py\nSYSTEM_PROMPT"] --> SP
    Tasks["tasks_service.list_tasks()"] --> UP
    UserMsg["User message"] --> UP
    SP --> OpenAI["OpenAI API"]
    UP --> OpenAI
```

**Why inject the task list into the prompt?**

The model cannot query the database directly.
By including the current tasks as text (`id | title | status | priority`),
the model can resolve references like "task #3" or "the login bug" without
any additional round-trips.

---

## 7. Data Model

The task table is intentionally simple — no auth, no ownership.

```mermaid
erDiagram
    TASKS {
        int id PK
        string title
        string description
        string status
        int priority
        datetime created_at
        datetime updated_at
    }
```

**Status values:** `todo` → `doing` → `done`

**Priority scale:** 1 (low) → 5 (urgent)
