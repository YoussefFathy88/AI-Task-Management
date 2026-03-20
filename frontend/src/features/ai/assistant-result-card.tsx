"use client";

import { Badge } from "@/components/ui/badge";
import type { AiActionResult } from "@/types/ai";

function formatActionLabel(action: AiActionResult["action"]) {
  return {
    create_task: "Create task",
    list_tasks: "List tasks",
    update_task_status: "Update status",
    complete_task: "Complete task",
    none: "No action",
  }[action];
}

function formatResultStatusLabel(status: string) {
  return {
    completed: "Completed",
    failed: "Failed",
    not_found: "Not found",
    ambiguous: "Needs choice",
    clarification_needed: "Needs details",
  }[status] ?? status.replaceAll("_", " ");
}

function formatTaskStatusLabel(status: string) {
  return {
    todo: "To do",
    doing: "In progress",
    done: "Done",
  }[status] ?? status;
}

export function AssistantResultCard({ result }: { result: AiActionResult }) {
  return (
    <div className="assistant-result-card">
      <div className="assistant-result-header">
        <div className="assistant-result-badges">
          <Badge tone="default">{formatActionLabel(result.action)}</Badge>
          <Badge tone="priority">{formatResultStatusLabel(result.status)}</Badge>
        </div>
        <p className="assistant-result-summary">{result.summary}</p>
      </div>

      {result.created_task ? (
        <div className="assistant-task-preview">
          <div className="assistant-task-preview-header">
            <strong>{result.created_task.title}</strong>
          </div>
          <div className="task-meta">
            <span>{formatTaskStatusLabel(result.created_task.status)}</span>
            <span>P{result.created_task.priority}</span>
            <span>Task #{result.created_task.id}</span>
          </div>
        </div>
      ) : null}

      {result.updated_task ? (
        <div className="assistant-task-preview">
          <div className="assistant-task-preview-header">
            <strong>{result.updated_task.title}</strong>
          </div>
          <div className="task-meta">
            <span>{formatTaskStatusLabel(result.updated_task.status)}</span>
            <span>P{result.updated_task.priority}</span>
            <span>Task #{result.updated_task.id}</span>
          </div>
        </div>
      ) : null}

      {result.tasks.length > 0 ? (
        <div className="assistant-preview-list">
          {result.tasks.slice(0, 4).map((task) => (
            <div className="assistant-task-preview" key={task.id}>
              <div className="assistant-task-preview-header">
                <strong>{task.title}</strong>
              </div>
              <div className="task-meta">
                <span>{formatTaskStatusLabel(task.status)}</span>
                <span>P{task.priority}</span>
                <span>Task #{task.id}</span>
              </div>
            </div>
          ))}
        </div>
      ) : null}
    </div>
  );
}
