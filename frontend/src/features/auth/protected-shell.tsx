"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, type PropsWithChildren } from "react";

import { Button } from "@/components/ui/button";
import { useAuth } from "@/hooks/use-auth";

export function ProtectedShell({ children }: PropsWithChildren) {
  const auth = useAuth();
  const pathname = usePathname();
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
        <header className="topbar">
          <div className="page-stack" style={{ gap: 8 }}>
            <span className="eyebrow">Protected area</span>
            <h1 className="page-title">Study and Learn Workspace</h1>
          </div>
          <div className="nav-row">
            <Link href="/app/tasks">
              <Button variant={pathname === "/app/tasks" ? "primary" : "ghost"}>Tasks</Button>
            </Link>
            <Link href="/app/ai">
              <Button variant={pathname === "/app/ai" ? "primary" : "ghost"}>AI chat</Button>
            </Link>
            <Button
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
