"""Configuration: safe .env loading and logging setup for RE-IQ."""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODEL = "gpt-4o-mini"
_PLACEHOLDER_MARKERS = ("<YOUR_KEY>", "your_key", "changeme")

load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    openai_model: str

    def __repr__(self) -> str:  # never leak the key through repr/logging
        return f"Settings(openai_api_key='***', openai_model='{self.openai_model}')"


def get_settings() -> Settings:
    """Read settings from the environment (.env). Raises ValueError if the key is missing or invalid."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model = os.getenv("OPENAI_MODEL", "").strip() or DEFAULT_MODEL

    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY is not set. Copy .env.example to .env and add your OpenAI API key."
        )
    if any(marker.lower() in api_key.lower() for marker in _PLACEHOLDER_MARKERS):
        raise ValueError(
            "OPENAI_API_KEY still contains the placeholder value. Replace <YOUR_KEY> in .env with your real key."
        )
    if not api_key.startswith("sk-"):
        raise ValueError("OPENAI_API_KEY looks invalid: OpenAI keys start with 'sk-'.")

    return Settings(openai_api_key=api_key, openai_model=model)


def configure_logging(level: int = logging.INFO) -> None:
    """Configure standard Python logging once for the whole app."""
    root = logging.getLogger()
    if root.handlers:
        return
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    )
    # Keep HTTP client chatter quiet so request details are not dumped into logs.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("openai").setLevel(logging.WARNING)
