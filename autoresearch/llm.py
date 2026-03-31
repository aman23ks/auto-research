from __future__ import annotations

import json
from typing import Type

from pydantic import BaseModel, ValidationError

from .config import Settings


class JSONParseError(RuntimeError):
    """Raised when the model fails to return valid JSON twice."""


def extract_json_block(text: str) -> str:
    text = text.strip()
    if text.startswith("{") or text.startswith("["):
        return text

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return text[start:end + 1]
    raise JSONParseError("No JSON object found in model response.")


class LLMClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = None
        if settings.openai_api_key:
            try:
                from openai import OpenAI  # lazy import so mock mode works without package
            except ImportError as exc:
                raise RuntimeError(
                    "The openai package is not installed. Run `pip install -r requirements.txt`."
                ) from exc
            self.client = OpenAI(
                api_key=settings.openai_api_key,
                base_url="https://api.groq.com/openai/v1",
            )

    def complete_json(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        schema: Type[BaseModel],
        model: str | None = None,
    ) -> BaseModel:
        if self.client is None:
            raise RuntimeError("GROQ_API_KEY is missing. Use --mock or set your API key.")

        active_model = model or self.settings.openai_model
        last_error: Exception | None = None
        retry_user_prompt = user_prompt

        for _attempt in range(2):
            response = self.client.chat.completions.create(
                model=active_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": retry_user_prompt},
                ],
                temperature=0.2,
            )
            content = response.choices[0].message.content or ""

            try:
                raw = extract_json_block(content)
                parsed = json.loads(raw)
                return schema.model_validate(parsed)
            except (json.JSONDecodeError, ValidationError, JSONParseError) as exc:
                last_error = exc
                retry_user_prompt = (
                    user_prompt
                    + f"\n\nYour last answer was invalid. Error: {exc}\nReturn ONLY valid JSON that matches the required schema."
                )

        raise JSONParseError(f"Failed to parse valid JSON after retry: {last_error}")
