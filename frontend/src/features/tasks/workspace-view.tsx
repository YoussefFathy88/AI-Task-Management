"use client";

import { useState } from "react";

import { AiAssistantWidget } from "@/features/ai/assistant-widget";
import { TaskBoard } from "@/features/tasks/task-board";
import { TaskModal } from "@/features/tasks/task-modal";
import { WorkspaceProvider, useWorkspace } from "@/features/tasks/workspace-context";
import type { TaskCreate } from "@/types/tasks";

function WorkspaceContent() {
  const { editingTask, stopEditing, createNewTask, updateExistingTask } = useWorkspace();
  const [createOpen, setCreateOpen] = useState(false);

  const modalOpen = createOpen || Boolean(editingTask);

  function closeModal() {
    setCreateOpen(false);
    stopEditing();
  }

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
    <div className="workspace-full">
      <section className="workspace-main workspace-main-full">
        <header className="kanban-board-header">
          <div className="page-stack workspace-tight">
            <h1 className="workspace-section-title">Workspace board</h1>
            <p className="muted">Kanban columns for backlog, active work, and completed tasks.</p>
          </div>
        </header>

        <TaskBoard onCreateClick={() => setCreateOpen(true)} />
      </section>

      <TaskModal
        open={modalOpen}
        title={editingTask ? "Edit task" : "Create task"}
        subtitle={
          editingTask
            ? "Update the selected card and save your changes."
            : "Add a new item to your backlog with title, description, status, and priority."
        }
        initialTask={editingTask}
        submitLabel={editingTask ? "Save changes" : "Create task"}
        onClose={closeModal}
        onSubmit={editingTask ? handleUpdate : handleCreate}
      />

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
