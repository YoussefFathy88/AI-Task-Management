"use client";

import { useRouter } from "next/navigation";
import { useEffect, type PropsWithChildren } from "react";

import { Button } from "@/components/ui/button";
import { useAuth } from "@/hooks/use-auth";

export function ProtectedShell({ children }: PropsWithChildren) {
  const auth = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (auth.ready && !auth.isAuthenticated) {
      router.replace("/login");
    }
  }, [auth.isAuthenticated, auth.ready, router]);

  if (!auth.ready || !auth.isAuthenticated) {
    return (
      <main className="shell">
        <div className="shell-inner">
          <div className="card">Checking your session...</div>
        </div>
      </main>
    );
  }

  return (
    <main className="shell">
      <div className="shell-inner">
        <header className="workspace-topbar workspace-topbar-card">
          <div className="page-stack workspace-tight">
            <span className="eyebrow">Protected workspace</span>
            <div className="workspace-brand-row">
              <div className="workspace-brand-mark">TF</div>
              <div className="page-stack workspace-tight">
                <strong>TaskFlow AI</strong>
                <span className="muted">Focused planning with an embedded assistant.</span>
              </div>
            </div>
          </div>
          <div className="workspace-topbar-actions">
            <Button
              className="workspace-logout-button"
              variant="secondary"
              onClick={() => {
                auth.logout();
                router.replace("/login");
              }}
            >
              Logout
            </Button>
          </div>
        </header>
        {children}
      </div>
    </main>
  );
}
