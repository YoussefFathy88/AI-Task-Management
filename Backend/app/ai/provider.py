"""
AI Provider
===========
Thin wrapper around the OpenAI client that returns a structured `AiDecision`
object instead of raw text.

Key idea — Structured Output:
    Instead of asking the model to write free-form text and then parsing it,
    we pass `AiDecision` as the `text_format` parameter.  OpenAI guarantees
    the response matches the schema exactly, so no string parsing is needed.
"""

import os

from openai import OpenAI

from app.ai.prompts.task_assistant_prompt import SYSTEM_PROMPT
from app.ai.schemas import AiDecision


class OpenAIProvider:
    """Wraps the OpenAI Responses API and returns validated `AiDecision` objects."""

    def __init__(self) -> None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY environment variable is not set.")

        self._client = OpenAI(api_key=api_key)
        self._model  = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    def get_decision(self, user_prompt: str) -> AiDecision:
        """
        Send the user's message to OpenAI and get back a structured decision.

        `responses.parse()` enforces the `AiDecision` schema on the model output,
        so the rest of the backend can trust the returned object is fully valid.
        """
        response = self._client.responses.parse(
            model=self._model,
            input=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": user_prompt},
            ],
            text_format=AiDecision,
        )

        parsed = response.output_parsed
        if parsed is None:
            raise RuntimeError("OpenAI returned a response that could not be parsed into AiDecision.")

        return parsed


# Module-level singleton — one client for the lifetime of the process.
# Creating an OpenAI client is cheap but there is no reason to do it per request.
ai_provider = OpenAIProvider()
