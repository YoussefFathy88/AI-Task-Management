"use client";

import { useEffect, useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import type { Task, TaskCreate, TaskStatus } from "@/types/tasks";

type TaskFormProps = {
  initialTask?: Task | null;
  submitLabel: string;
  onCancel?: () => void;
  onSubmit: (payload: TaskCreate) => Promise<void>;
};

const initialState: TaskCreate = {
  title: "",
  description: "",
  status: "todo",
  priority: 3,
};

export function TaskForm({ initialTask, submitLabel, onCancel, onSubmit }: TaskFormProps) {
  const [form, setForm] = useState<TaskCreate>(initialState);
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (initialTask) {
      setForm({
        title: initialTask.title,
        description: initialTask.description ?? "",
        status: initialTask.status,
        priority: initialTask.priority,
      });
      return;
    }
    setForm(initialState);
  }, [initialTask]);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setIsSubmitting(true);

    try {
      await onSubmit({
        ...form,
        description: form.description?.trim() || null,
      });
      if (!initialTask) {
        setForm(initialState);
      }
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : "Unable to save task");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form className="page-stack" onSubmit={handleSubmit}>
      <Input
        label="Title"
        name="title"
        value={form.title}
        onChange={(event) => setForm((current) => ({ ...current, title: event.target.value }))}
        required
      />
      <Textarea
        label="Description"
        name="description"
        value={form.description ?? ""}
        onChange={(event) =>
          setForm((current) => ({ ...current, description: event.target.value }))
        }
      />
      <label className="field">
        <span className="field-label">Status</span>
        <select
          className="field-select"
          value={form.status}
          onChange={(event) =>
            setForm((current) => ({ ...current, status: event.target.value as TaskStatus }))
          }
        >
          <option value="todo">To do</option>
          <option value="doing">Doing</option>
          <option value="done">Done</option>
        </select>
      </label>
      <Input
        label="Priority"
        name="priority"
        type="number"
        min={1}
        max={5}
        value={form.priority}
        onChange={(event) =>
          setForm((current) => ({ ...current, priority: Number(event.target.value) }))
        }
        required
      />
      {error ? <p className="status-error">{error}</p> : null}
      <div className="inline-actions">
        <Button disabled={isSubmitting} type="submit">
          {isSubmitting ? "Saving..." : submitLabel}
        </Button>
        {onCancel ? (
          <Button type="button" variant="ghost" onClick={onCancel}>
            Cancel
          </Button>
        ) : null}
      </div>
    </form>
  );
}
