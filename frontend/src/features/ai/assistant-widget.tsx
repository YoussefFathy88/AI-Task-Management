"use client";

import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { ChatBubble } from "@/features/ai/chat-bubble";
import { Textarea } from "@/components/ui/textarea";
import { useWorkspace } from "@/features/tasks/workspace-context";
import { sendAiMessage } from "@/services/ai-api";
import type { AiActionResult, ChatMessage } from "@/types/ai";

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
            <div className="assistant-panel-header-copy">
              <span className="eyebrow">AI Assistant</span>
              <h2 className="workspace-section-title">TaskFlow companion</h2>
              <p className="muted assistant-panel-subtitle">
                Ask for task creation, updates, or quick workspace summaries without
                leaving the board.
              </p>
            </div>
            <Button className="assistant-close-button" variant="ghost" onClick={() => setIsOpen(false)} type="button">
              Close
            </Button>
          </div>

          <div className="assistant-chat-list">
            {messages.length === 0 ? (
              <div className="assistant-empty-state">
                <span className="assistant-empty-kicker">Try one of these</span>
                <strong>Create a high priority API task</strong>
                <strong>Show my urgent tasks</strong>
                <strong>Move task 7 to in progress</strong>
              </div>
            ) : null}
            {messages.map((message) => (
              <ChatBubble
                key={message.id}
                role={message.role}
                title={message.role === "assistant" ? "TaskFlow AI" : "You"}
                result={message.result}
              >
                <p>{message.content}</p>
              </ChatBubble>
            ))}
          </div>

          {error ? <p className="status-error">{error}</p> : null}
          <form className="assistant-composer-shell" onSubmit={handleSend}>
            <Textarea
              className="assistant-composer-textarea"
              label="Message"
              name="assistant-message"
              placeholder="Message TaskFlow AI..."
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
            />
            <div className="assistant-composer-actions">
              <p className="assistant-composer-hint">
                Shift your workflow with natural language updates and quick summaries.
              </p>
              <Button className="assistant-send-button" disabled={pending} type="submit">
                {pending ? "Working..." : "Send"}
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
