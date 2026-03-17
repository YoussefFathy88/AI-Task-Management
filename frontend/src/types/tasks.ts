export type TaskStatus = "todo" | "doing" | "done";

export type TaskCreate = {
  title: string;
  description?: string | null;
  status: TaskStatus;
  priority: number;
};

export type TaskUpdate = {
  title?: string;
  description?: string | null;
  status?: TaskStatus;
  priority?: number;
};

export type Task = TaskCreate & {
  id: number;
};
