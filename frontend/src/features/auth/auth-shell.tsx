"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, type PropsWithChildren } from "react";

import { Card } from "@/components/ui/card";
import { useAuth } from "@/hooks/use-auth";

type AuthShellProps = PropsWithChildren<{
  title: string;
  subtitle: string;
  alternateHref: string;
  alternateLabel: string;
}>;

export function AuthShell({
  title,
  subtitle,
  alternateHref,
  alternateLabel,
  children,
}: AuthShellProps) {
  const auth = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (auth.ready && auth.isAuthenticated) {
      router.replace("/app/tasks");
    }
  }, [auth.isAuthenticated, auth.ready, router]);

  return (
    <main className="shell">
      <div className="shell-inner auth-grid">
        <section className="page-stack">
          <span className="eyebrow">Authentication</span>
          <h1 className="page-title">{title}</h1>
          <p className="lede">{subtitle}</p>
          <p className="muted">
            The frontend talks directly to your existing FastAPI auth endpoints and stores the JWT
            locally for protected task requests.
          </p>
        </section>

        <Card>
          <div className="page-stack">
            {children}
            <p className="muted">
              <Link href={alternateHref}>{alternateLabel}</Link>
            </p>
          </div>
        </Card>
      </div>
    </main>
  );
}
