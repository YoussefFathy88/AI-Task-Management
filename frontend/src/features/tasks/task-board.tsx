"use client";

import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { TaskCard } from "@/features/tasks/task-card";
import { useWorkspace } from "@/features/tasks/workspace-context";
import type { TaskStatus } from "@/types/tasks";

const sections: Array<{ key: TaskStatus; label: string; description: string }> = [
  { key: "todo", label: "Backlog", description: "Ideas, requests, and work waiting to start." },
  { key: "doing", label: "In progress", description: "Active work happening right now." },
  { key: "done", label: "Completed", description: "Finished work and recent wins." },
];

export function TaskBoard() {
  const { tasks, statusFilter, isLoading, error, startEditing, removeTask } = useWorkspace();

  return (
    <div className="workspace-board">
      {error ? <div className="empty-state">{error}</div> : null}
      {isLoading ? <div className="empty-state">Loading your workspace...</div> : null}

      {!isLoading &&
        sections
          .filter((section) => statusFilter === "all" || section.key === statusFilter)
          .map((section) => {
          const sectionTasks = tasks.filter((task) => task.status === section.key);

          return (
            <section className="workspace-lane" key={section.key}>
              <header className="workspace-lane-header">
                <div className="page-stack workspace-tight">
                  <div className="workspace-lane-heading-row">
                    <h2 className="workspace-lane-title">{section.label}</h2>
                    <Badge tone={section.key}>{sectionTasks.length}</Badge>
                  </div>
                  <p className="muted">{section.description}</p>
                </div>
              </header>

              {sectionTasks.length === 0 ? (
                <Card className="workspace-empty-card">
                  <div className="empty-state">
                    No tasks here yet. Create one in the panel or ask the assistant.
                  </div>
                </Card>
              ) : (
                <div className="workspace-lane-list">
                  {sectionTasks.map((task) => (
                    <TaskCard key={task.id} task={task} onEdit={startEditing} onDelete={removeTask} />
                  ))}
                </div>
              )}
            </section>
          );
        })}
    </div>
  );
}
