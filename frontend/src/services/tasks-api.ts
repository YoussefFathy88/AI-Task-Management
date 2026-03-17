import { apiRequest } from "@/lib/api-client";
import type { Task, TaskCreate, TaskStatus, TaskUpdate } from "@/types/tasks";

export function listTasks(status?: TaskStatus | "all"): Promise<Task[]> {
  const query = status && status !== "all" ? `?status=${status}` : "";
  return apiRequest<Task[]>(`/tasks${query}`, { auth: true });
}

export function createTask(payload: TaskCreate): Promise<Task> {
  return apiRequest<Task>("/tasks", {
    method: "POST",
    body: payload,
    auth: true,
  });
}

export function updateTask(taskId: number, payload: TaskUpdate): Promise<Task> {
  return apiRequest<Task>(`/tasks/${taskId}`, {
    method: "PATCH",
    body: payload,
    auth: true,
  });
}

export function deleteTask(taskId: number): Promise<void> {
  return apiRequest<void>(`/tasks/${taskId}`, {
    method: "DELETE",
    auth: true,
  });
}
