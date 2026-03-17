"use client";

import { useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { sendAiMessage } from "@/services/ai-api";
import type { AiActionResult, ChatMessage } from "@/types/ai";

export function AiChatPanel() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [draft, setDraft] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastResult, setLastResult] = useState<AiActionResult | null>(null);

  async function handleSend(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!draft.trim()) {
      return;
    }

    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: draft.trim(),
      createdAt: new Date().toISOString(),
    };

    setMessages((current) => [...current, userMessage]);
    setDraft("");
    setPending(true);
    setError(null);

    try {
      const result = await sendAiMessage({ message: userMessage.content });
      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: result.assistant_message,
          createdAt: new Date().toISOString(),
        },
      ]);
      setLastResult(result.result);
    } catch (sendError) {
      setError(sendError instanceof Error ? sendError.message : "Unable to send message");
    } finally {
      setPending(false);
    }
  }

  return (
    <div className="split">
      <Card>
        <div className="page-stack">
          <div>
            <h2>AI chat</h2>
            <p className="muted">
              This panel now calls the authenticated backend AI route, which handles prompt
              construction, structured parsing, and task actions server-side.
            </p>
          </div>
          <div className="chat-list">
            {messages.length === 0 ? (
              <div className="empty-state">
                Ask the assistant to create a task, list tasks, or mark a task as done.
              </div>
            ) : null}
            {messages.map((message) => (
              <div
                key={message.id}
                className={`message ${
                  message.role === "assistant" ? "message-assistant" : "message-user"
                }`}
              >
                <strong>{message.role === "assistant" ? "Assistant" : "You"}</strong>
                <p>{message.content}</p>
              </div>
            ))}
          </div>
          {error ? <p className="status-error">{error}</p> : null}
          <form className="page-stack" onSubmit={handleSend}>
            <Textarea
              label="Message"
              name="message"
              placeholder="Create a task to prepare system design slides tomorrow at 6 PM"
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
            />
            <Button disabled={pending} type="submit">
              {pending ? "Thinking..." : "Send"}
            </Button>
          </form>
        </div>
      </Card>

      <Card>
        <div className="page-stack">
          <div>
            <h2>AI action result</h2>
            <p className="muted">
              The backend returns structured action data so the UI can render created tasks,
              updated tasks, and task lists without brittle string parsing.
            </p>
          </div>
          {lastResult ? (
            <div className="task-card">
              <div className="inline-actions">
                <Badge>{lastResult.action}</Badge>
                <Badge>{lastResult.status}</Badge>
              </div>
              <strong>{lastResult.summary}</strong>
              {lastResult.created_task ? (
                <div className="message message-assistant">
                  <strong>Created task</strong>
                  <p>{lastResult.created_task.title}</p>
                  <div className="task-meta">
                    <span>Status: {lastResult.created_task.status}</span>
                    <span>Priority: {lastResult.created_task.priority}</span>
                  </div>
                </div>
              ) : null}
              {lastResult.updated_task ? (
                <div className="message message-assistant">
                  <strong>Updated task</strong>
                  <p>{lastResult.updated_task.title}</p>
                  <div className="task-meta">
                    <span>Status: {lastResult.updated_task.status}</span>
                    <span>Priority: {lastResult.updated_task.priority}</span>
                  </div>
                </div>
              ) : null}
              {lastResult.tasks.length > 0 ? (
                <div className="page-stack">
                  <strong>Returned tasks</strong>
                  {lastResult.tasks.map((task) => (
                    <div className="message" key={task.id}>
                      <p>{task.title}</p>
                      <div className="task-meta">
                        <span>Status: {task.status}</span>
                        <span>Priority: {task.priority}</span>
                      </div>
                    </div>
                  ))}
                </div>
              ) : null}
              <div className="task-meta">
                <span>Structured backend contract</span>
                <span>Ready for richer AI actions later</span>
              </div>
            </div>
          ) : (
            <div className="empty-state">
              Send a message like "show my urgent tasks" or "mark the docker task as done".
            </div>
          )}
        </div>
      </Card>
    </div>
  );
}
