import type { Task } from "@/types/tasks";

export type ChatRole = "user" | "assistant";

export type ChatMessage = {
  id: string;
  role: ChatRole;
  content: string;
  createdAt: string;
};

export type AiActionType =
  | "create_task"
  | "list_tasks"
  | "update_task_status"
  | "complete_task"
  | "none";

export type AiActionResult = {
  action: AiActionType;
  status: string;
  summary: string;
  created_task?: Task | null;
  updated_task?: Task | null;
  tasks: Task[];
};

export type AiChatRequest = {
  message: string;
};

export type AiChatResult = {
  assistant_message: string;
  result: AiActionResult;
};
