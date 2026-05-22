"use client";

import { TaskCard } from "@/features/tasks/task-card";
import type { Task, TaskStatus } from "@/types/tasks";

type KanbanColumnProps = {
  status: TaskStatus;
  label: string;
  columnClass: string;
  tasks: Task[];
  showCreateButton?: boolean;
  onCreateClick?: () => void;
  onEdit: (task: Task) => void;
  onDelete: (taskId: number) => void;
};

function PlusIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path
        d="M12 5v14M5 12h14"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
      />
    </svg>
  );
}

export function KanbanColumn({
  status,
  label,
  columnClass,
  tasks,
  showCreateButton = false,
  onCreateClick,
  onEdit,
  onDelete,
}: KanbanColumnProps) {
  return (
    <section className={`kanban-column ${columnClass}`} data-status={status}>
      <header className="kanban-column-header">
        <h2 className="kanban-column-title">
          {label}
          <span className="kanban-column-count">({tasks.length})</span>
        </h2>
      </header>

      <div className="kanban-column-body">
        {tasks.length === 0 ? (
          <div className="kanban-empty-state">
            {showCreateButton
              ? "No tasks here yet. Create one below or ask the assistant."
              : "No tasks here yet."}
          </div>
        ) : (
          <div className="kanban-column-list">
            {tasks.map((task) => (
              <TaskCard key={task.id} task={task} onEdit={onEdit} onDelete={onDelete} />
            ))}
          </div>
        )}
      </div>

      {showCreateButton && onCreateClick ? (
        <button type="button" className="kanban-create-button" onClick={onCreateClick}>
          <PlusIcon />
          <span>Create task</span>
        </button>
      ) : null}
    </section>
  );
}
