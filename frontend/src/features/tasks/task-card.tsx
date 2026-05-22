"use client";

import type { ReactNode } from "react";

import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import type { Task } from "@/types/tasks";

type TaskCardProps = {
  task: Task;
  onEdit: (task: Task) => void;
  onDelete: (taskId: number) => void;
};

function priorityLabel(priority: number) {
  if (priority >= 5) return "Critical";
  if (priority === 4) return "High";
  if (priority === 3) return "Medium";
  return "Low";
}

function statusLabel(status: Task["status"]) {
  return {
    todo: "To do",
    doing: "In progress",
    done: "Done",
  }[status];
}

function IconButton({
  label,
  onClick,
  variant = "default",
  children,
}: {
  label: string;
  onClick: () => void;
  variant?: "default" | "danger";
  children: ReactNode;
}) {
  return (
    <button
      type="button"
      className={`kanban-icon-button ${variant === "danger" ? "kanban-icon-button-danger" : ""}`}
      onClick={onClick}
      aria-label={label}
      title={label}
    >
      {children}
    </button>
  );
}

function EditIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path
        d="M4 20h4l10.5-10.5a2.1 2.1 0 0 0-3-3L5 17v3Z"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <path
        d="m13.5 6.5 4 4"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function TrashIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path
        d="M4 7h16M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2m2 0v12a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2V7h10Z"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export function TaskCard({ task, onEdit, onDelete }: TaskCardProps) {
  return (
    <Card className="kanban-task-card">
      <article className="kanban-task-content">
        <div className="kanban-task-top">
          <div className="kanban-task-copy">
            <span className="kanban-task-id">#{task.id}</span>
            <h3 className="kanban-task-title">{task.title}</h3>
            <p className="kanban-task-description">
              {task.description?.trim() ||
                "No description yet. Use the assistant or editor to add more context."}
            </p>
          </div>
          <div className="kanban-task-actions">
            <IconButton label={`Edit ${task.title}`} onClick={() => onEdit(task)}>
              <EditIcon />
            </IconButton>
            <IconButton label={`Delete ${task.title}`} variant="danger" onClick={() => onDelete(task.id)}>
              <TrashIcon />
            </IconButton>
          </div>
        </div>

        <footer className="kanban-task-footer">
          <span className="kanban-task-priority-meta">P{task.priority}</span>
          <div className="kanban-task-badges">
            <Badge tone={task.status}>{statusLabel(task.status)}</Badge>
            <Badge tone="priority">{priorityLabel(task.priority)}</Badge>
          </div>
        </footer>
      </article>
    </Card>
  );
}
