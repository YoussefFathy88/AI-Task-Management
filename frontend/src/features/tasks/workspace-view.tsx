"use client";

import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { AiAssistantWidget } from "@/features/ai/assistant-widget";
import { TaskBoard } from "@/features/tasks/task-board";
import { TaskForm } from "@/features/tasks/task-form";
import { WorkspaceProvider, useWorkspace } from "@/features/tasks/workspace-context";
import type { TaskCreate, TaskStatus } from "@/types/tasks";

function WorkspaceContent() {
  const {
    tasks,
    statusFilter,
    setStatusFilter,
    editingTask,
    stopEditing,
    createNewTask,
    updateExistingTask,
  } = useWorkspace();

  const visibleTasks =
    statusFilter === "all" ? tasks : tasks.filter((task) => task.status === statusFilter);

  async function handleCreate(payload: TaskCreate) {
    await createNewTask(payload);
  }

  async function handleUpdate(payload: TaskCreate) {
    if (!editingTask) {
      return;
    }
    await updateExistingTask(editingTask.id, payload);
  }

  return (
    <div className="workspace-shell-grid">
      <section className="workspace-main">
        <Card className="workspace-hero-card">
          <div className="workspace-hero">
            <div className="page-stack workspace-tight">
              <span className="eyebrow">TaskFlow AI Workspace</span>
              <h1 className="workspace-headline">A calm workspace for planning, shipping, and closing work.</h1>
              <p className="lede">
                Tasks stay front and center, while AI sits one click away as an embedded assistant
                that can create, list, and update work without pulling you out of context.
              </p>
            </div>
            <div className="workspace-stats">
              <Card className="workspace-stat-card">
                <strong>{tasks.length}</strong>
                <span className="muted">Total tasks</span>
              </Card>
              <Card className="workspace-stat-card">
                <strong>{tasks.filter((task) => task.status === "doing").length}</strong>
                <span className="muted">In progress</span>
              </Card>
              <Card className="workspace-stat-card">
                <strong>{tasks.filter((task) => task.status === "done").length}</strong>
                <span className="muted">Completed</span>
              </Card>
            </div>
          </div>
        </Card>

        <div className="workspace-toolbar">
          <div className="page-stack workspace-tight">
            <h2 className="workspace-section-title">Workspace board</h2>
            <p className="muted">Grouped by status for fast scanning, updates, and follow-through.</p>
          </div>
          <div className="workspace-filter-row">
            {(["all", "todo", "doing", "done"] as const).map((filter) => (
              <button
                key={filter}
                className={`filter-pill ${statusFilter === filter ? "filter-pill-active" : ""}`}
                onClick={() => setStatusFilter(filter as TaskStatus | "all")}
                type="button"
              >
                {filter === "all" ? "All tasks" : filter}
              </button>
            ))}
            <Badge tone="default">{visibleTasks.length} visible</Badge>
          </div>
        </div>

        <TaskBoard />
      </section>

      <aside className="workspace-sidebar">
        <Card className="workspace-create-card">
          <div className="page-stack">
            <div className="page-stack workspace-tight">
              <span className="eyebrow">Workspace actions</span>
              <h2 className="workspace-section-title">{editingTask ? "Edit task" : "Quick create"}</h2>
              <p className="muted">
                {editingTask
                  ? "Refine the selected card without leaving the workspace."
                  : "Capture new work quickly, then let AI help expand it."}
              </p>
            </div>
            <TaskForm
              initialTask={editingTask}
              submitLabel={editingTask ? "Save changes" : "Create task"}
              onCancel={editingTask ? stopEditing : undefined}
              onSubmit={editingTask ? handleUpdate : handleCreate}
            />
          </div>
        </Card>
      </aside>

      <AiAssistantWidget />
    </div>
  );
}

export function WorkspaceView() {
  return (
    <WorkspaceProvider>
      <WorkspaceContent />
    </WorkspaceProvider>
  );
}
