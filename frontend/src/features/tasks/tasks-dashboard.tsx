"use client";

import { useEffect, useMemo, useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { createTask, deleteTask, listTasks, updateTask } from "@/services/tasks-api";
import type { Task, TaskCreate, TaskStatus } from "@/types/tasks";
import { TaskForm } from "@/features/tasks/task-form";

export function TasksDashboard() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [statusFilter, setStatusFilter] = useState<TaskStatus | "all">("all");
  const [editingTask, setEditingTask] = useState<Task | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  async function loadTasks(filter: TaskStatus | "all" = statusFilter) {
    setIsLoading(true);
    setError(null);

    try {
      const nextTasks = await listTasks(filter);
      setTasks(nextTasks);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load tasks");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    loadTasks(statusFilter);
  }, [statusFilter]);

  async function handleCreate(payload: TaskCreate) {
    await createTask(payload);
    await loadTasks(statusFilter);
  }

  async function handleUpdate(payload: TaskCreate) {
    if (!editingTask) {
      return;
    }
    await updateTask(editingTask.id, payload);
    setEditingTask(null);
    await loadTasks(statusFilter);
  }

  async function handleDelete(taskId: number) {
    await deleteTask(taskId);
    if (editingTask?.id === taskId) {
      setEditingTask(null);
    }
    await loadTasks(statusFilter);
  }

  const totalLabel = useMemo(() => `${tasks.length} task${tasks.length === 1 ? "" : "s"}`, [tasks]);

  return (
    <div className="split">
      <section className="page-stack">
        <Card>
          <div className="page-stack">
            <div className="topbar" style={{ marginBottom: 0 }}>
              <div>
                <h2>Tasks</h2>
                <p className="muted">Your backend-enforced, owner-scoped task list.</p>
              </div>
              <Badge>{totalLabel}</Badge>
            </div>

            <label className="field">
              <span className="field-label">Filter by status</span>
              <select
                className="field-select"
                value={statusFilter}
                onChange={(event) => setStatusFilter(event.target.value as TaskStatus | "all")}
              >
                <option value="all">All</option>
                <option value="todo">To do</option>
                <option value="doing">Doing</option>
                <option value="done">Done</option>
              </select>
            </label>

            {error ? <p className="status-error">{error}</p> : null}

            {isLoading ? <div className="empty-state">Loading tasks...</div> : null}
            {!isLoading && tasks.length === 0 ? (
              <div className="empty-state">No tasks yet for this filter. Create one on the right.</div>
            ) : null}

            <div className="task-list">
              {tasks.map((task) => (
                <Card key={task.id}>
                  <article className="task-card">
                    <div className="topbar" style={{ marginBottom: 0 }}>
                      <div className="page-stack" style={{ gap: 6 }}>
                        <strong>{task.title}</strong>
                        <span className="muted">{task.description || "No description"}</span>
                      </div>
                      <Badge>{task.status}</Badge>
                    </div>
                    <div className="task-meta">
                      <span>Priority {task.priority}</span>
                      <span>Task #{task.id}</span>
                    </div>
                    <div className="inline-actions">
                      <Button variant="ghost" onClick={() => setEditingTask(task)}>
                        Edit
                      </Button>
                      <Button variant="danger" onClick={() => handleDelete(task.id)}>
                        Delete
                      </Button>
                    </div>
                  </article>
                </Card>
              ))}
            </div>
          </div>
        </Card>
      </section>

      <section className="page-stack">
        <Card>
          <div className="page-stack">
            <h2>{editingTask ? "Edit task" : "Create task"}</h2>
            <p className="muted">
              {editingTask
                ? "Changes are sent to the existing backend PATCH endpoint."
                : "New tasks are created against the protected backend POST endpoint."}
            </p>
            <TaskForm
              initialTask={editingTask}
              submitLabel={editingTask ? "Update task" : "Create task"}
              onCancel={editingTask ? () => setEditingTask(null) : undefined}
              onSubmit={editingTask ? handleUpdate : handleCreate}
            />
          </div>
        </Card>
      </section>
    </div>
  );
}
