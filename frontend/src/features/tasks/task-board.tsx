"use client";

import { KanbanColumn } from "@/features/tasks/kanban-column";
import { useWorkspace } from "@/features/tasks/workspace-context";
import type { TaskStatus } from "@/types/tasks";

const sections: Array<{ key: TaskStatus; label: string; columnClass: string }> = [
  { key: "todo", label: "Backlog", columnClass: "kanban-column-todo" },
  { key: "doing", label: "In progress", columnClass: "kanban-column-doing" },
  { key: "done", label: "Completed", columnClass: "kanban-column-done" },
];

type TaskBoardProps = {
  onCreateClick: () => void;
};

export function TaskBoard({ onCreateClick }: TaskBoardProps) {
  const { tasks, isLoading, error, startEditing, removeTask } = useWorkspace();

  return (
    <div className="kanban-board">
      {error ? <div className="kanban-board-message empty-state">{error}</div> : null}
      {isLoading ? <div className="kanban-board-message empty-state">Loading your workspace...</div> : null}

      {!isLoading &&
        sections.map((section) => {
          const sectionTasks = tasks.filter((task) => task.status === section.key);
          const isBacklog = section.key === "todo";

          return (
            <KanbanColumn
              key={section.key}
              status={section.key}
              label={section.label}
              columnClass={section.columnClass}
              tasks={sectionTasks}
              showCreateButton={isBacklog}
              onCreateClick={isBacklog ? onCreateClick : undefined}
              onEdit={startEditing}
              onDelete={removeTask}
            />
          );
        })}
    </div>
  );
}
