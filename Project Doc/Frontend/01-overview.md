# Frontend Overview

Purpose: explain how the current Next.js frontend is organized, what the user experiences, and why the UI is shaped as a single workspace instead of disconnected screens.

## What This Frontend Is Doing

The frontend is a Next.js App Router application that turns the backend into a usable product surface. Instead of treating tasks and AI as separate destinations, the current implementation centers everything around one protected workspace:

- authentication gates entry into the app
- the task board is the main work surface
- the quick-create form sits in the workspace sidebar
- the AI assistant lives as a floating drawer on top of the same workspace

That means the user never has to leave the board to create, inspect, or update work.

```mermaid
flowchart LR
  A["Public entry"] --> B["Login / Register"]
  B --> C["Protected workspace shell"]
  C --> D["Task board"]
  C --> E["Quick create panel"]
  C --> F["Floating AI assistant"]
  F --> G["Backend /ai/chat"]
  G --> D
```

## Main Frontend Ideas

### 1. Product-first layout

The important design decision is that tasks are the primary interface. The AI assistant is supportive, not dominant. This keeps the product understandable even without AI.

### 2. Feature-based structure

The app avoids placing too much logic in route files. Most behavior lives inside feature modules such as:

- `features/auth`
- `features/tasks`
- `features/ai`

This makes the code easier to teach, extend, and refactor later.

### 3. Client-side coordination

The frontend owns the short-lived UI state:

- current task list in memory
- editing state
- auth token presence
- AI chat thread inside the drawer

The backend remains the source of truth for persisted data.

## Why This Design?

- It keeps the workspace feeling like a real product instead of a demo with separate pages.
- It makes tutorial explanation easier because each concern has a visible home.
- It gives AI a clear supporting role: useful, embedded, but not structurally entangled with everything else.

## Current Imperfection

The auth state is currently token-based on the client side, which is simple for study purposes but not as production-hardened as an HttpOnly cookie session. For this project, that tradeoff keeps the learning path more straightforward.
