"""Groq chat completions via the OpenAI-compatible endpoint."""

from __future__ import annotations

import os

import requests

from utils.config import Config

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
TIMEOUT = int(os.getenv("GROQ_TIMEOUT", "300"))


class GroqError(Exception):
    pass


class GroqAuthError(GroqError):
    pass


def generate(prompt: str, cfg: Config, system_prompt: str = "", model: str = GROQ_MODEL) -> str:
    """Send a chat completion request to Groq."""
    if not cfg.groq_api_key or cfg.groq_api_key == "ENV_PLACEHOLDER":
        raise GroqAuthError("Groq API key is not set. Add it in Settings.")

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    payload = {"model": model, "messages": messages}

    headers = {"Authorization": f"Bearer {cfg.groq_api_key}"}

    try:
        resp = requests.post(GROQ_URL, json=payload, headers=headers, timeout=TIMEOUT)
    except requests.exceptions.Timeout:
        raise GroqError("Groq took too long to respond. Try again.") from None
    except requests.exceptions.RequestException as exc:
        raise GroqError(f"Could not reach Groq: {exc.__class__.__name__}.") from exc

    if resp.status_code == 401:
        raise GroqAuthError("Groq authentication failed. Check your API key in Settings.")
    if resp.status_code == 429:
        raise GroqError("Groq rate limit reached. Wait a moment and try again.")
    if resp.status_code != 200:
        raise GroqError(f"Groq returned an unexpected status ({resp.status_code}).")

    try:
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise GroqError("Groq returned a malformed response. Try again.") from exc

    if not content or not content.strip():
        raise GroqError("Groq returned an empty response. Try again.")

    return content.strip()
