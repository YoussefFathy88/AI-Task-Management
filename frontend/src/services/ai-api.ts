import { apiRequest } from "@/lib/api-client";
import type { AiChatRequest, AiChatResult } from "@/types/ai";

export function sendAiMessage(payload: AiChatRequest): Promise<AiChatResult> {
  return apiRequest<AiChatResult>("/ai/chat", {
    method: "POST",
    body: payload,
    auth: true,
  });
}
