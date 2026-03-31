from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    openai_api_key: str | None = os.getenv("GROQ_API_KEY")
    openai_model: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    openai_writer_model: str = os.getenv("GROQ_WRITER_MODEL", "llama-3.3-70b-versatile")
    request_timeout_seconds: int = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "20"))
    max_critic_iterations: int = 2
