"use client";

import { useEffect } from "react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { TaskForm } from "@/features/tasks/task-form";
import type { Task, TaskCreate } from "@/types/tasks";

type TaskModalProps = {
  open: boolean;
  title: string;
  subtitle?: string;
  initialTask?: Task | null;
  submitLabel: string;
  onClose: () => void;
  onSubmit: (payload: TaskCreate) => Promise<void>;
};

export function TaskModal({
  open,
  title,
  subtitle,
  initialTask,
  submitLabel,
  onClose,
  onSubmit,
}: TaskModalProps) {
  useEffect(() => {
    if (!open) {
      return;
    }

    function onKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        onClose();
      }
    }

    document.addEventListener("keydown", onKeyDown);
    document.body.style.overflow = "hidden";

    return () => {
      document.removeEventListener("keydown", onKeyDown);
      document.body.style.overflow = "";
    };
  }, [open, onClose]);

  if (!open) {
    return null;
  }

  async function handleSubmit(payload: TaskCreate) {
    await onSubmit(payload);
    onClose();
  }

  return (
    <div className="task-modal-root" role="presentation">
      <button
        type="button"
        className="task-modal-backdrop"
        aria-label="Close dialog"
        onClick={onClose}
      />
      <div className="task-modal-dialog" role="dialog" aria-modal="true" aria-labelledby="task-modal-title">
        <Card className="task-modal-card">
          <header className="task-modal-header">
            <div className="page-stack workspace-tight">
              <span className="eyebrow">Workspace</span>
              <h2 id="task-modal-title" className="workspace-section-title">
                {title}
              </h2>
              {subtitle ? <p className="muted">{subtitle}</p> : null}
            </div>
            <Button type="button" variant="ghost" className="task-modal-close" onClick={onClose}>
              Close
            </Button>
          </header>
          <TaskForm
            initialTask={initialTask}
            submitLabel={submitLabel}
            onCancel={onClose}
            onSubmit={handleSubmit}
          />
        </Card>
      </div>
    </div>
  );
}
