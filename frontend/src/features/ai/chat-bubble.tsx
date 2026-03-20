"use client";

import type { PropsWithChildren } from "react";

import { AssistantResultCard } from "@/features/ai/assistant-result-card";
import type { AiActionResult, ChatRole } from "@/types/ai";

type ChatBubbleProps = PropsWithChildren<{
  role: ChatRole;
  title: string;
  result?: AiActionResult;
}>;

export function ChatBubble({ role, title, result, children }: ChatBubbleProps) {
  return (
    <div className={`assistant-message assistant-message-${role}`}>
      <div className="assistant-message-meta">
        <span className="assistant-message-role">{title}</span>
      </div>
      <div className="assistant-message-body">{children}</div>
      {result ? <AssistantResultCard result={result} /> : null}
    </div>
  );
}
