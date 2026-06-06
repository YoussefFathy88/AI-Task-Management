# TaskFlow AI

![TaskFlow AI Demo](Frontend/Project_Demo.png)

TaskFlow AI is a full-stack task management workspace built for learning, architecture practice, and product-oriented experimentation. It combines a FastAPI backend, a Next.js Frontend, PostgreSQL persistence, and an OpenAI-powered assistant that can create, list, and update tasks through natural language.

The project is designed to be educational as well as practical. It aims to show how a modern product can be structured cleanly across Frontend, backend, and AI layers without turning into a monolith.

## Project Goal

The goal of TaskFlow AI is to demonstrate how to build a small but complete productivity product with:

- a clean task management domain
- JWT-based authentication and ownership-based authorization
- a modern Frontend workspace experience
- an AI assistant integrated into real product flows instead of isolated demos
- code structure that is easy to explain, study, and extend

## Core Features

- User registration and login
- Protected task workspace
- Task CRUD with per-user ownership rules
- AI assistant that can:
  - create tasks from natural language
  - list tasks with lightweight filters
  - update task status
- PostgreSQL persistence with Alembic migrations
- Docker-based local setup

## Tech Stack

### Frontend

- Next.js App Router
- TypeScript
- React 19

### Backend

- FastAPI
- SQLAlchemy
- Alembic
- PostgreSQL
- JWT authentication

### AI

- OpenAI API
- Structured AI output through backend schemas
- Orchestrator / provider / tools separation

## Prerequisites

To run the project comfortably, you should have:

- Docker Desktop
- Docker Compose
- Python 3.11+ if you want to run the backend outside Docker
- Node.js 20+ if you want to run the Frontend outside Docker
- A valid OpenAI API key for AI features

## Project Structure

```text
AI-Task-Management/
├── Backend/
│   ├── app/
│   │   ├── ai/
│   │   ├── db/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   └── services/
│   ├── alembic/
│   ├── .env.example
│   ├── alembic.ini
│   ├── dockerfile
│   └── requirements.txt
├── Frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   ├── features/
│   │   ├── hooks/
│   │   ├── lib/
│   │   ├── services/
│   │   └── types/
│   ├── dockerfile
│   └── package.json
├── Project Doc/
│   ├── Frontend/
│   ├── Backend/
│   └── AI/
└── docker-compose.yml
```

## Architecture Overview

### Backend Architecture

The backend follows a layered structure:

- Router -> Service -> Database

Responsibilities:

- routers handle HTTP concerns
- services contain business logic
- models represent database tables
- schemas define request and response contracts
- the AI module orchestrates LLM-driven actions without bypassing task services

### Frontend Architecture

The Frontend is organized by feature rather than by large page files:

- `features/auth`
- `features/tasks`
- `features/ai`

The main user experience is a protected workspace where:

- tasks are the main surface
- quick create/edit sits in the sidebar
- AI is a floating assistant layered on top of the same workspace

### AI Architecture

The AI module is intentionally separated into focused parts:

- `orchestrator.py` coordinates the flow
- `provider.py` wraps the OpenAI SDK call
- `schemas.py` defines structured AI contracts
- `tools.py` maps decisions onto real task service operations
- `prompts/` stores prompt instructions separately

This keeps the AI feature maintainable and easier to explain.

## Environment Variables

The backend uses `Backend/.env`.

Start from:

```env
DATABASE_URL=postgresql+psycopg2://tasks_user:tasks_pass@localhost:5433/tasks_db
TEST_DATABASE_URL=postgresql+psycopg2://tasks_user:tasks_pass@localhost:5433/tasks_db
APP_ENV=development
DEBUG=true
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini
```

The Frontend expects:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

## Running With Docker

This is the recommended setup for local development. Source code is mounted into the containers so changes hot-reload automatically:

- **Backend**: `uvicorn --reload` watches `Backend/app`
- **Frontend**: `next dev` with file polling (works on Windows + Docker)

```bash
docker compose up --build
```

After the first build, you can usually run `docker compose up` without `--build` unless dependencies change.

Services:

- Frontend: `http://localhost:3003`
- Backend API: `http://localhost:8000`
- Swagger docs: `http://localhost:8000/docs`
- Postgres DB: `localhost:5433` (backend and pytest both use this; tests reset tables per run)

## Running Without Docker

### Backend

```bash
cd Backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend

```bash
cd Frontend
npm install
npm run dev
```

## Database Migrations

Alembic is already configured in the backend.

Typical commands:

```bash
cd Backend
alembic upgrade head
alembic revision --autogenerate -m "your migration message"
```

If you are using Docker:

```bash
docker compose exec backend alembic upgrade head
```

## API Overview

### Auth

- `POST /auth/register`
- `POST /auth/login`

### Tasks

- `POST /tasks`
- `GET /tasks`
- `GET /tasks/{task_id}`
- `PATCH /tasks/{task_id}`
- `DELETE /tasks/{task_id}`

### AI

- `POST /ai/chat`

The AI endpoint is authenticated and scoped to the current user’s tasks.

## Development Notes

- The backend currently uses a simple hardcoded JWT secret in code, which should move to environment-based configuration for stronger production readiness.
- The AI layer is structured and stable for task actions, but conversation memory is still intentionally lightweight.
- The project includes educational documentation under `Project Doc/` for deeper architecture study.

## Documentation

Additional architecture documents live in:

- [Project Doc/Frontend](/c:/Users/youss/Study%20and%20Learn/Project%20Doc/Frontend)
- [Project Doc/Backend](/c:/Users/youss/Study%20and%20Learn/Project%20Doc/Backend)
- [Project Doc/AI](/c:/Users/youss/Study%20and%20Learn/Project%20Doc/AI)

These documents explain the implementation in a teaching-oriented format with Mermaid diagrams.

## Why This Project Matters

TaskFlow AI is not only a CRUD demo and not only an AI experiment. It is a study-focused reference project that shows how product UX, backend design, and AI orchestration can work together in a clean and understandable way.
