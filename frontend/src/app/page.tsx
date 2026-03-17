import Link from "next/link";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

export default function HomePage() {
  return (
    <main className="shell">
      <div className="shell-inner hero">
        <section className="page-stack">
          <span className="eyebrow">Existing backend, fresh frontend</span>
          <h1 className="headline">Tasks, auth, and AI-ready workflows in one clean client.</h1>
          <p className="lede">
            This frontend is built around your existing FastAPI backend. Authentication uses the
            live JWT endpoints, tasks use the protected CRUD API, and the AI panel is structured to
            swap from mock responses to a future backend endpoint with minimal churn.
          </p>
          <div className="actions">
            <Link href="/login">
              <Button>Login</Button>
            </Link>
            <Link href="/register">
              <Button variant="secondary">Create account</Button>
            </Link>
            <Link href="/app/tasks">
              <Button variant="ghost">Go to app</Button>
            </Link>
          </div>
        </section>

        <Card>
          <div className="page-stack">
            <h2>Frontend modules</h2>
            <div className="page-stack">
              <div>
                <strong>features/auth</strong>
                <p className="muted">Register and login forms that store the backend JWT locally.</p>
              </div>
              <div>
                <strong>features/tasks</strong>
                <p className="muted">Task list, create, edit, delete, and status filter flows.</p>
              </div>
              <div>
                <strong>features/ai</strong>
                <p className="muted">Mock chat and suggested task output, ready for real AI later.</p>
              </div>
            </div>
          </div>
        </Card>
      </div>
    </main>
  );
}
