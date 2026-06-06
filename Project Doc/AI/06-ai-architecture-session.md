# AI Architecture and Workflow Session

Purpose: explain the AI architecture of TaskFlow AI in a presentation-friendly way, focusing on the real project workflow from user message to backend action and Frontend result.

## Session Goal

- Explain where the AI component fits in the product.
- Show the real AI workflow from Frontend message to backend action result.
- Make the AI architecture easy to understand for presentation.
- Show how prompt building, structured output, and tools work together.
- Clarify how the AI component stays safe by reusing the backend service layer.

## Session Roadmap

```mermaid
flowchart LR
  A["Where AI fits"] --> B["AI module structure"]
  B --> C["Prompt and context"]
  C --> D["Structured decision"]
  D --> E["Tool execution"]
  E --> F["Backend service reuse"]
  F --> G["Frontend result"]
```

## Where AI Fits In The Product

```mermaid
flowchart LR
  A["Frontend AI Widget"] --> B["/ai/chat route"]
  B --> C["AI Module"]
  C --> D["Task Services"]
  D --> E["Database"]
```

The AI feature is part of the backend architecture, not a detached external component. It lives behind the `/ai/chat` endpoint and still respects the same business rules as normal task routes.

## Big Picture AI Architecture

```mermaid
flowchart TD
  A["/ai/chat router"] --> B["orchestrator"]
  B --> C["prompt builder"]
  C --> B
  B --> D["provider"]
  D --> B
  B --> E["AI schemas"]
  E --> B
  B --> F["tools"]
  F --> B
  D --> E
  E --> G["tasks_service"]
  G --> E
  D --> H["OpenAI API"]
  H --> D
```

### Main building blocks

- `router`: receives the HTTP request
- `orchestrator`: coordinates the whole AI workflow
- `prompt builder`: prepares task-aware context
- `provider`: sends prompt + schema to OpenAI
- `schemas`: define the structured decision contract passed to the provider
- `tools`: translate AI decisions into backend actions
- `tasks_service`: performs the real task operations

## AI Folder Structure

```mermaid
flowchart TD
  A["Backend/app/ai"] --> B["orchestrator.py"]
  A --> C["provider.py"]
  A --> D["tools.py"]
  A --> E["schemas.py"]
  A --> F["logger.py"]
  A --> G["prompts/"]
  G --> H["task_assistant_prompt.py"]
```

The AI logic is not put into a single huge route file. Each part has one clear responsibility, which makes the feature easier to explain and extend.

## End-to-End AI Workflow

```mermaid
sequenceDiagram
  participant U as User
  participant FE as Frontend AI Widget
  participant R as /ai/chat Router
  participant O as orchestrator
  participant P as prompt builder
  participant SC as AI schemas
  participant L as provider
  participant T as tools
  participant S as tasks_service
  participant DB as Database

  U->>FE: Send natural language message
  FE->>R: POST /ai/chat
  R->>O: handle_ai_chat()
  O->>S: Load current user tasks
  S-->>O: Existing tasks
  O->>P: Build prompt context
  P-->>O: Final user prompt
  O->>SC: Use AiDecision schema contract
  SC-->>O: Structured output definition
  O->>L: Get structured decision(user prompt, schema)
  L-->>O: AiDecision
  O->>T: Execute selected action
  T->>S: Reuse task service logic
  S->>DB: Read or write data
  DB-->>S: Result
  S-->>T: Domain result
  T-->>O: AiActionResult
  O-->>R: AiChatResponse
  R-->>FE: Assistant message + structured result
```

This is the main story of the whole AI component. The model decides, but the backend executes.

## Step 1: Prompt and Context Building

```mermaid
flowchart LR
  A["User message"] --> D["build_user_prompt()"]
  B["Authenticated user context"] --> D
  C["Current tasks"] --> D
  D --> E["Final user prompt returned to orchestrator"]
```

The AI is not asked to act on the message alone. The backend first enriches the prompt with:

- the current authenticated user
- the user’s current task list
- the raw user message

This makes the model more grounded and helps it make better decisions, especially for task lookup and status updates.

## Step 1.5: JSON Contract Before Calling The AI

```mermaid
flowchart LR
  A["Backend defines AiDecision schema"] --> B["Convert schema into output contract"]
  B --> C["Provider sends prompt + contract to model"]
  C --> D["Model returns structured response"]
```

Before the AI call happens, the backend already knows what shape it wants back.

That expected shape is the **JSON contract** represented by `AiDecision` and its nested payloads. In practice, the provider uses this schema as the contract for the model output, so the model is not asked for “any answer.” It is asked for an answer that matches the backend structure.

### Contract example before the AI call

```json
{
  "assistant_message": "string",
  "action": "create_task | list_tasks | update_task_status | complete_task | none",
  "create_task": {
    "title": "string",
    "description": "string | null",
    "status": "todo | doing | done",
    "priority": 1
  },
  "list_tasks": {
    "status": "todo | doing | done | null",
    "min_priority": 1,
    "title_query": "string | null"
  },
  "update_task_status": {
    "task_id": 7,
    "task_title": "string | null",
    "task_reference": "string | null",
    "status": "todo | doing | done"
  },
  "complete_task": null
}
```

### Why this section matters

- it shows the contract exists before the model responds
- it explains that the backend is constraining the output format
- it helps the audience understand why the tools can trust the structure enough to validate and execute it

## Step 1.6: Why The Schema Matters

```mermaid
flowchart LR
  A["Normal prompt only"] --> B["Normal LLM free-form text"]
  C["Prompt + AiDecision schema"] --> D["Structured output for backend tools"]
```

Without the schema, the model would mostly return normal conversational text. With the schema, the backend asks the model to return data in a shape that the tool layer can validate and execute.

### Key message

The schema is what turns this from a normal chat response into an application action workflow.

## Step 2: Structured Decision Instead of Free Text

```mermaid
flowchart LR
  A["SYSTEM_PROMPT"] --> C["OpenAI provider call"]
  B["User prompt"] --> C
  D["AiDecision schema"] --> C
  C --> E["Structured output returned as AiDecision"]
```

The AI does not return unstructured text only. It is asked to return a structured object that matches the backend schema.

### Why this is powerful

- easier backend validation
- safer action execution
- cleaner Frontend rendering
- less fragile than text parsing

## The Core AI Decision Schema

```mermaid
flowchart TD
  A["AiDecision"] --> B["assistant_message"]
  A --> C["action"]
  A --> D["create_task payload"]
  A --> E["list_tasks payload"]
  A --> F["update_task_status payload"]
  A --> G["complete_task payload"]
```

The schema acts like a contract. It tells the model what kind of structured output the backend expects. Usually only one action branch is relevant at a time. The chosen `action` tells the tool layer which payload to use.

### Example `AiDecision` JSON

```json
{
  "assistant_message": "Creating a high-priority task for API endpoint documentation.",
  "action": "create_task",
  "create_task": {
    "title": "Document API endpoints",
    "description": "Write clear notes for the available backend endpoints.",
    "status": "todo",
    "priority": 5
  },
  "list_tasks": null,
  "update_task_status": null,
  "complete_task": null
}
```

### Why this JSON example is important

- it shows exactly what the provider wants back from the LLM
- it shows why the tools can work safely with the result
- it shows that only the relevant branch is filled while the others stay `null`

## Schema Position In The Workflow

```mermaid
flowchart LR
  A["SYSTEM_PROMPT"] --> D["Provider call"]
  B["User prompt"] --> D
  C["AiDecision schema"] --> D
  D --> E["OpenAI model"]
  E --> F["Structured AiDecision output"]
  F --> G["tools.py"]
```

### Teaching point

The schema is not just a Python model sitting on the side. It is an active part of the provider call and one of the most important controls in the AI workflow.

## Supported AI Actions

```mermaid
flowchart LR
  A["AI Actions"] --> B["create_task"]
  A --> C["list_tasks"]
  A --> D["update_task_status"]
  A --> E["none"]
```

Examples:

- `"Create a task"` -> `create_task`
- `"Show my urgent tasks"` -> `list_tasks`
- `"Move task 7 to in progress"` -> `update_task_status`

## Step 3: Tool Execution Layer

```mermaid
flowchart LR
  A["AiDecision"] --> B["tools.py"]
  B --> C["Validate selected payload branch"]
  C --> D["Call tasks_service"]
  D --> E["Build AiActionResult"]
  E --> F["Return to orchestrator"]
```

The tool layer is the bridge between the AI decision and the real backend domain logic. It prevents the model from directly mutating the database. The model suggests an action, but the backend tool layer decides how to execute it safely.

## Why Reusing `tasks_service` Is Important

```mermaid
flowchart LR
  A["Normal /tasks routes"] --> B["tasks_service"]
  C["AI tools"] --> B
  B --> D["Database"]
```

AI does not bypass the backend architecture. Both normal API routes and AI-driven actions use the same task service layer.

### Why this is good

- one source of business rules
- consistent ownership enforcement
- less duplicated logic
- cleaner maintenance

## Create Task AI Flow

```mermaid
sequenceDiagram
  participant O as orchestrator
  participant L as provider
  participant T as tools
  participant S as tasks_service
  participant DB as Database

  O->>L: Ask for structured decision
  L-->>O: action=create_task + payload
  O->>T: execute_ai_action()
  T->>S: create_task(TaskCreate, owner_id)
  S->>DB: Insert new task row
  DB-->>S: Persisted task
  S-->>T: Created task domain object
  T-->>O: AiActionResult(created_task)
```

The AI does not directly create a task row. It first returns structured task fields, then the tool layer converts those into a real task creation call.

## List Tasks AI Flow

```mermaid
sequenceDiagram
  participant O as orchestrator
  participant L as provider
  participant T as tools
  participant S as tasks_service
  participant DB as Database

  O->>L: Ask for structured decision
  L-->>O: action=list_tasks + filters
  O->>T: execute_ai_action()
  T->>S: list_tasks(owner_id, status)
  S->>DB: Query user-scoped tasks
  DB-->>S: Matching task rows
  S-->>T: Task list
  T-->>O: AiActionResult(tasks)
```

The AI does not invent task results. It asks for a list action, and the backend fetches the real user-scoped tasks.

## Update Task Status AI Flow

```mermaid
sequenceDiagram
  participant O as orchestrator
  participant L as provider
  participant T as tools
  participant S as tasks_service
  participant DB as Database

  O->>L: Ask for structured decision
  L-->>O: action=update_task_status + task reference + status
  O->>T: execute_ai_action()
  T->>S: resolve_task_for_owner(...)
  S->>DB: Query user-scoped task match
  DB-->>S: Matching task or ambiguity result
  S-->>T: Resolution result
  T->>S: update_task(...)
  S->>DB: Persist status update
  DB-->>S: Updated task row
  S-->>T: Updated task
  T-->>O: AiActionResult(updated_task)
```

The update flow is more complex because the backend must resolve which task the user means before changing its status.

## Task Resolution Concept

```mermaid
flowchart TD
  A["User request to update task"] --> B["task_id if available"]
  A --> C["task_title if available"]
  A --> D["task_reference fallback"]
  B --> E["Resolve task for current user"]
  C --> E
  D --> E
  E --> F["Resolved"]
  E --> G["Ambiguous"]
  E --> H["Not found"]
```

Task resolution is what makes the AI useful without making it dangerous. The backend can detect:

- exact matches
- ambiguous matches
- missing matches

and respond safely.

## AI Output Back to the Frontend

```mermaid
flowchart LR
  A["AiActionResult"] --> B["assistant_message"]
  A --> C["summary"]
  A --> D["created_task"]
  A --> E["updated_task"]
  A --> F["tasks list"]
```

The Frontend receives a structured result, so it can render:

- assistant text
- result summary
- created task preview
- updated task preview
- listed task cards

without guessing how to interpret the backend output.

## Why This AI Architecture Works

- It separates concerns clearly.
- It avoids mixing OpenAI logic directly into the router.
- It uses structured output instead of fragile text parsing.
- It reuses the backend service layer safely.
- It keeps AI integrated with the existing product architecture.

## Suggested Presentation Flow

1. Start with where AI fits in the product.
2. Show the AI module structure.
3. Walk through the end-to-end workflow.
4. Explain prompt/context building.
5. Explain why the schema is essential.
6. Explain structured decision with `AiDecision`.
7. Show the tool layer and service reuse.
8. Walk through create, list, and update flows.
9. Explain task resolution.
10. End with Frontend result rendering.

## Suggested Follow-up Topic

`Prompt Design and Structured Output in TaskFlow AI`
