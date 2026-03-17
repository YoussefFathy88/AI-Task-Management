# AI Tool-Calling Flow

Purpose: explain how structured AI output becomes safe backend actions, especially for task updates.

## From Decision To Action

The provider returns an `AiDecision`, not raw text. That decision is then interpreted by the tool layer.

```mermaid
flowchart TD
  A["AiDecision"] --> B{"action type"}
  B -->|create_task| C["build TaskCreate payload"]
  B -->|list_tasks| D["apply filters"]
  B -->|update_task_status| E["resolve target task"]
  E --> F{"resolved?"}
  F -->|yes| G["tasks_service.update_task(...)"]
  F -->|ambiguous| H["return candidate tasks"]
  F -->|no| I["return not_found"]
```

## Task Resolution

The update path is now more deliberate:

- supports explicit `task_id`
- supports `task_title`
- supports fallback `task_reference`
- parses references like `task 7` and `#7`
- normalizes titles for safer matching
- returns ambiguous matches instead of pretending nothing was found

```mermaid
flowchart LR
  A["task_id / task_title / task_reference"] --> B["resolution helper"]
  B --> C["ID match"]
  B --> D["Exact normalized title match"]
  B --> E["Safe partial match"]
  E --> F{"single or many?"}
  F -->|single| G["resolved task"]
  F -->|many| H["ambiguous result"]
```

## Why This Design?

The important idea is that the AI is not trusted to be precise enough on its own. The backend resolves the target safely before mutating anything. That is exactly where maintainability and safety meet.
