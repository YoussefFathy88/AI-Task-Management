# Task Workspace Flow

Purpose: explain how the workspace board, quick-create panel, and in-memory workspace state work together to make task management feel immediate.

## The Core Idea

The workspace is not just a page. It is a coordinated surface:

- `WorkspaceProvider` loads and stores tasks
- `TaskBoard` presents grouped task cards
- `TaskForm` creates or edits tasks
- the board updates immediately after mutations

```mermaid
flowchart TD
  A["WorkspaceView"] --> B["WorkspaceProvider"]
  B --> C["TaskBoard"]
  B --> D["TaskForm"]
  B --> E["AI Assistant Widget"]

  D --> F["tasks-api create/update"]
  C --> G["tasks-api delete/update"]
  F --> B
  G --> B
```

## How The Board Works

The task board is the main surface because that is where the user scans work. Tasks are grouped by status to reduce cognitive load:

- backlog / todo
- in progress / doing
- done

This grouping gives the workspace a Jira-lite feeling without introducing the complexity of drag-and-drop boards.

## Task Mutation Flow

```mermaid
sequenceDiagram
  participant U as User
  participant F as Task Form
  participant W as WorkspaceProvider
  participant API as tasks-api
  participant B as Backend /tasks

  U->>F: Create or edit task
  F->>W: submit payload
  W->>API: createTask / updateTask
  API->>B: POST or PATCH /tasks
  B-->>API: Task DTO
  API-->>W: Updated task
  W-->>U: Board re-renders
```

## Why This Design?

- the board remains the center of gravity
- task state is shared in one place
- forms stay reusable
- AI and manual actions can both update the same workspace state

## Current Imperfection

The board uses status grouping but not drag-and-drop transitions. That is a reasonable stopping point for now because it keeps the implementation teachable while still feeling product-like.
