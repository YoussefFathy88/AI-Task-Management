# Frontend Authentication Flow

Purpose: explain how the frontend moves a user from public pages into the protected workspace using JWT tokens from the existing FastAPI backend.

## What Happens

The auth flow is intentionally simple:

1. the user opens `/login` or `/register`
2. the form calls the backend auth endpoint
3. on login, the frontend stores the access token
4. protected layouts check whether the token exists
5. unauthenticated users are redirected back to `/login`

```mermaid
sequenceDiagram
  participant U as User
  participant L as Login Form
  participant A as auth-api
  participant B as Backend /auth/login
  participant T as token storage
  participant P as ProtectedShell

  U->>L: Submit email + password
  L->>A: login(payload)
  A->>B: POST /auth/login
  B-->>A: access_token
  A->>T: save token
  L->>P: navigate into protected app
  P->>T: read token
  P-->>U: show workspace
```

## Files Involved

- `features/auth/login-form.tsx`
- `features/auth/register-form.tsx`
- `features/auth/protected-shell.tsx`
- `hooks/use-auth.ts`
- `services/auth-api.ts`
- `lib/token-storage.ts`

## Why The Protected Shell Matters

The protected shell is doing more than a redirect. It also creates the feeling of entering the product:

- branded top bar
- logout action
- session gate before rendering the workspace

That gives the app a clear “inside vs outside” boundary.

## Why This Design?

- easy to understand for learning
- easy to explain in a tutorial
- low coupling between route pages and auth internals

## Current Imperfection

The token is stored client-side instead of using server-managed cookies. For a teaching project, that keeps the flow concrete and visible. For a larger production app, session handling could be made more secure and SSR-aware.
