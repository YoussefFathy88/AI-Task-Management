"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type PropsWithChildren,
} from "react";

import { createTask, deleteTask, listTasks, updateTask } from "@/services/tasks-api";
import type { AiActionResult } from "@/types/ai";
import type { Task, TaskCreate, TaskStatus, TaskUpdate } from "@/types/tasks";

type WorkspaceContextValue = {
  tasks: Task[];
  statusFilter: TaskStatus | "all";
  isLoading: boolean;
  error: string | null;
  editingTask: Task | null;
  setStatusFilter: (value: TaskStatus | "all") => void;
  startEditing: (task: Task) => void;
  stopEditing: () => void;
  refreshTasks: (filter?: TaskStatus | "all") => Promise<void>;
  createNewTask: (payload: TaskCreate) => Promise<void>;
  updateExistingTask: (taskId: number, payload: TaskUpdate) => Promise<void>;
  removeTask: (taskId: number) => Promise<void>;
  applyAiResult: (result: AiActionResult) => Promise<void>;
};

const WorkspaceContext = createContext<WorkspaceContextValue | null>(null);

export function WorkspaceProvider({ children }: PropsWithChildren) {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [statusFilter, setStatusFilter] = useState<TaskStatus | "all">("all");
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [editingTask, setEditingTask] = useState<Task | null>(null);

  const refreshTasks = useCallback(
    async (_filter: TaskStatus | "all" = statusFilter) => {
      setIsLoading(true);
      setError(null);

      try {
        const nextTasks = await listTasks("all");
        setTasks(nextTasks);
      } catch (loadError) {
        setError(loadError instanceof Error ? loadError.message : "Unable to load tasks");
      } finally {
        setIsLoading(false);
      }
    },
    [statusFilter],
  );

  useEffect(() => {
    void refreshTasks(statusFilter);
  }, [refreshTasks, statusFilter]);

  async function createNewTask(payload: TaskCreate) {
    const created = await createTask(payload);
    setTasks((current) => [created, ...current]);
  }

  async function updateExistingTask(taskId: number, payload: TaskUpdate) {
    const updated = await updateTask(taskId, payload);
    setTasks((current) => current.map((task) => (task.id === taskId ? updated : task)));
    setEditingTask(null);
  }

  async function removeTask(taskId: number) {
    await deleteTask(taskId);
    setTasks((current) => current.filter((task) => task.id !== taskId));
    if (editingTask?.id === taskId) {
      setEditingTask(null);
    }
  }

  async function applyAiResult(result: AiActionResult) {
    if (result.created_task) {
      setTasks((current) => [result.created_task!, ...current]);
    }

    if (result.updated_task) {
      setTasks((current) =>
        current.map((task) => (task.id === result.updated_task!.id ? result.updated_task! : task)),
      );
    }

    if (result.action !== "none") {
      await refreshTasks(statusFilter);
    }
  }

  const value = useMemo<WorkspaceContextValue>(
    () => ({
      tasks,
      statusFilter,
      isLoading,
      error,
      editingTask,
      setStatusFilter,
      startEditing: setEditingTask,
      stopEditing: () => setEditingTask(null),
      refreshTasks,
      createNewTask,
      updateExistingTask,
      removeTask,
      applyAiResult,
    }),
    [editingTask, error, isLoading, refreshTasks, statusFilter, tasks],
  );

  return <WorkspaceContext.Provider value={value}>{children}</WorkspaceContext.Provider>;
}

export function useWorkspace() {
  const context = useContext(WorkspaceContext);
  if (!context) {
    throw new Error("useWorkspace must be used inside WorkspaceProvider");
  }
  return context;
}
