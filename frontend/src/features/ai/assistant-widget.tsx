"use client";

import { useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { useWorkspace } from "@/features/tasks/workspace-context";
import { sendAiMessage } from "@/services/ai-api";
import type { AiActionResult, ChatMessage } from "@/types/ai";

function formatActionLabel(action: AiActionResult["action"]) {
  return {
    create_task: "create task",
    list_tasks: "list tasks",
    update_task_status: "update status",
    complete_task: "complete task",
    none: "no action",
  }[action];
}

function formatResultStatusLabel(status: string) {
  return {
    completed: "completed",
    failed: "failed",
    not_found: "not found",
    ambiguous: "needs choice",
    clarification_needed: "needs details",
  }[status] ?? status.replaceAll("_", " ");
}

function formatTaskStatusLabel(status: string) {
  return {
    todo: "to do",
    doing: "in progress",
    done: "done",
  }[status] ?? status;
}

function ResultBlock({ result }: { result: AiActionResult }) {
  return (
    <div className="assistant-result">
      <div className="inline-actions">
        <Badge tone="default">{formatActionLabel(result.action)}</Badge>
        <Badge tone="priority">{formatResultStatusLabel(result.status)}</Badge>
      </div>
      <p className="muted">{result.summary}</p>
      {result.created_task ? (
        <div className="assistant-task-preview">
          <strong>{result.created_task.title}</strong>
          <div className="task-meta">
            <span>{formatTaskStatusLabel(result.created_task.status)}</span>
            <span>P{result.created_task.priority}</span>
          </div>
        </div>
      ) : null}
      {result.updated_task ? (
        <div className="assistant-task-preview">
          <strong>{result.updated_task.title}</strong>
          <div className="task-meta">
            <span>{formatTaskStatusLabel(result.updated_task.status)}</span>
            <span>P{result.updated_task.priority}</span>
          </div>
        </div>
      ) : null}
      {result.tasks.length > 0 ? (
        <div className="page-stack workspace-tight">
          {result.tasks.slice(0, 4).map((task) => (
            <div className="assistant-task-preview" key={task.id}>
              <strong>{task.title}</strong>
              <div className="task-meta">
                <span>{formatTaskStatusLabel(task.status)}</span>
                <span>P{task.priority}</span>
              </div>
            </div>
          ))}
        </div>
      ) : null}
    </div>
  );
}

export function AiAssistantWidget() {
  const { applyAiResult } = useWorkspace();
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<Array<ChatMessage & { result?: AiActionResult }>>([]);
  const [draft, setDraft] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSend(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const content = draft.trim();
    if (!content) {
      return;
    }

    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content,
      createdAt: new Date().toISOString(),
    };

    setMessages((current) => [...current, userMessage]);
    setDraft("");
    setPending(true);
    setError(null);
    setIsOpen(true);

    try {
      const response = await sendAiMessage({ message: content });
      await applyAiResult(response.result);
      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: response.assistant_message,
          createdAt: new Date().toISOString(),
          result: response.result,
        },
      ]);
    } catch (sendError) {
      setError(sendError instanceof Error ? sendError.message : "Unable to reach the assistant");
    } finally {
      setPending(false);
    }
  }

  return (
    <>
      {isOpen ? (
        <div className="assistant-backdrop" onClick={() => setIsOpen(false)} role="presentation" />
      ) : null}

      <div className={`assistant-drawer ${isOpen ? "assistant-drawer-open" : ""}`}>
        <Card className="assistant-panel">
          <div className="assistant-panel-header">
            <div className="page-stack workspace-tight">
              <span className="eyebrow">AI Assistant</span>
              <h2 className="workspace-section-title">TaskFlow companion</h2>
              <p className="muted">
                Ask it to create work, surface priorities, or close finished tasks.
              </p>
            </div>
            <Button variant="ghost" onClick={() => setIsOpen(false)} type="button">
              Close
            </Button>
          </div>

          <div className="assistant-chat-list">
            {messages.length === 0 ? (
              <div className="empty-state">
                Try: "Create a high priority API task" or "Show my urgent tasks."
              </div>
            ) : null}
            {messages.map((message) => (
              <div
                className={`assistant-bubble assistant-bubble-${message.role}`}
                key={message.id}
              >
                <strong>{message.role === "assistant" ? "TaskFlow AI" : "You"}</strong>
                <p>{message.content}</p>
                {message.result ? <ResultBlock result={message.result} /> : null}
              </div>
            ))}
          </div>

          {error ? <p className="status-error">{error}</p> : null}
          <form className="assistant-composer" onSubmit={handleSend}>
            <Textarea
              label="Assistant message"
              name="assistant-message"
              placeholder="Create a task to document the API endpoints with high priority"
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
            />
            <div className="assistant-composer-actions">
              <Button disabled={pending} type="submit">
                {pending ? "Working..." : "Send to assistant"}
              </Button>
            </div>
          </form>
        </Card>
      </div>

      <button
        className="assistant-fab"
        onClick={() => setIsOpen((current) => !current)}
        type="button"
      >
        <span className="assistant-fab-dot" />
        AI
      </button>
    </>
  );
}
