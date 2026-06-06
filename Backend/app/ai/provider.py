"""OpenAI client — returns structured `AiDecision` objects via the Responses API."""

import os

from openai import OpenAI

from app.ai import ai_logger
from app.ai.prompts.task_assistant_prompt import SYSTEM_PROMPT
from app.ai.schemas import AiDecision

_api_key = os.getenv("OPENAI_API_KEY")
if not _api_key:
    raise RuntimeError("OPENAI_API_KEY environment variable is not set.")

_model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")


def get_decision(user_prompt: str) -> AiDecision:
    """Send the user's message to OpenAI and return a validated `AiDecision`."""
    response = OpenAI(api_key=_api_key).responses.parse(
        model=_model,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        text_format=AiDecision,
    )

    parsed = response.output_parsed
    if parsed is None:
        raise RuntimeError("OpenAI returned a response that could not be parsed into AiDecision.")

    # ── Step 3 logging ─────────────────────────────────────────────────────────
    ai_logger.log_step3_llm(parsed, model=_model)

    return parsed
