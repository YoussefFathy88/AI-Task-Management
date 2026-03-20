"use client";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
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

export function TaskCard({ task, onEdit, onDelete }: TaskCardProps) {
  return (
    <Card className="workspace-task-card">
      <article className="workspace-task-content">
        <div className="workspace-task-eyebrow">
          <span className="workspace-task-id">Task #{task.id}</span>
          <span className="workspace-task-meta-separator" />
          <span className="workspace-task-slug">{statusLabel(task.status)}</span>
        </div>

        <div className="workspace-task-header">
          <div className="page-stack workspace-tight">
            <h3 className="workspace-task-title">{task.title}</h3>
            <p className="workspace-task-description">
              {task.description?.trim() ||
                "No description yet. Use the assistant or editor to add more context."}
            </p>
          </div>
          <div className="workspace-task-badges">
            <Badge tone={task.status}>{statusLabel(task.status)}</Badge>
            <Badge tone="priority">{priorityLabel(task.priority)}</Badge>
          </div>
        </div>

        <div className="workspace-task-footer">
          <div className="task-meta">
            <span>P{task.priority}</span>
            <span>{priorityLabel(task.priority)} priority</span>
            <span>No due date</span>
          </div>
          <div className="workspace-task-actions">
            <Button className="workspace-task-button" variant="ghost" onClick={() => onEdit(task)}>
              Edit
            </Button>
            <Button className="workspace-task-button" variant="danger" onClick={() => onDelete(task.id)}>
              Delete
            </Button>
          </div>
        </div>
      </article>
    </Card>
  );
}
