import os

from openai import OpenAI

from app.ai.prompts.task_assistant_prompt import SYSTEM_PROMPT
from app.ai.schemas import AiDecision


class OpenAIProvider:
    def __init__(self) -> None:
        # Initialize the OpenAI client once so the provider can be reused for
        # multiple AI requests in a predictable way.
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured")

        self._client = OpenAI(api_key=api_key)
        self._model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    def get_decision(self, user_prompt: str) -> AiDecision:
        # Ask the model for a structured action plan instead of free-form text,
        # so the rest of the backend can work with validated data.
        response = self._client.responses.parse(
            model=self._model,
            input=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            text_format=AiDecision,
        )

        parsed = response.output_parsed
        if parsed is None:
            raise RuntimeError("AI response could not be parsed")

        return parsed
