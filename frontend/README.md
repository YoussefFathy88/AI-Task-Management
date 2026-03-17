# Frontend Setup

## Environment

Create `.env.local` from `.env.example`:

```bash
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

## Install and Run

```bash
cd frontend
npm install
npm run dev
```

The app expects the FastAPI backend to already be running on the configured base URL.
For the real AI flow, the backend also needs `OPENAI_API_KEY` and `OPENAI_MODEL` configured.

## Routes

- `/login`
- `/register`
- `/app/tasks`
- `/app/ai`

## Notes

- Auth uses the existing backend JWT endpoints.
- Task views use the protected backend task endpoints.
- The AI feature is mock-only for now and is structured to later call a real backend endpoint.
