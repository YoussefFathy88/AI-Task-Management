"use client";

import type { PropsWithChildren } from "react";

export function AppShell({ children }: PropsWithChildren) {
  return (
    <main className="shell">
      <div className="shell-inner">
        <header className="workspace-topbar workspace-topbar-card">
          <div className="page-stack workspace-tight">
            <span className="eyebrow">Task workspace</span>
            <div className="workspace-brand-row">
              <div className="workspace-brand-mark">TF</div>
              <div className="page-stack workspace-tight">
                <strong>TaskFlow AI</strong>
                <span className="muted">Focused planning with an embedded assistant.</span>
              </div>
            </div>
          </div>
        </header>
        {children}
      </div>
    </main>
  );
}
