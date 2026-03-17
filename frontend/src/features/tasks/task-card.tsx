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

export function TaskCard({ task, onEdit, onDelete }: TaskCardProps) {
  return (
    <Card className="workspace-task-card">
      <article className="workspace-task-content">
        <div className="workspace-task-header">
          <div className="page-stack workspace-tight">
            <h3 className="workspace-task-title">{task.title}</h3>
            <p className="workspace-task-description">
              {task.description?.trim() ||
                "No description yet. Use the assistant or editor to add more context."}
            </p>
          </div>
          <div className="workspace-task-badges">
            <Badge tone={task.status}>{task.status}</Badge>
            <Badge tone="priority">{priorityLabel(task.priority)}</Badge>
          </div>
        </div>

        <div className="workspace-task-footer">
          <div className="task-meta">
            <span>P{task.priority}</span>
            <span>Task #{task.id}</span>
            <span>No due date</span>
          </div>
          <div className="inline-actions">
            <Button variant="ghost" onClick={() => onEdit(task)}>
              Edit
            </Button>
            <Button variant="danger" onClick={() => onDelete(task.id)}>
              Delete
            </Button>
          </div>
        </div>
      </article>
    </Card>
  );
}
