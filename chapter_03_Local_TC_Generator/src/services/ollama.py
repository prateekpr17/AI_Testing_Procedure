"""Ollama chat completions via the OpenAI-compatible /v1 endpoint."""

from __future__ import annotations

import os

import requests

from utils.config import Config

TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "600"))


class OllamaError(Exception):
    pass


def generate(prompt: str, cfg: Config, system_prompt: str = "") -> str:
    """Send a chat completion request to the local Ollama server."""
    url = f"{cfg.ollama_url.rstrip('/')}/v1/chat/completions"
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    payload = {"model": cfg.ollama_model, "messages": messages, "stream": False}

    try:
        resp = requests.post(url, json=payload, timeout=TIMEOUT)
    except requests.exceptions.Timeout:
        raise OllamaError("Ollama took too long to respond. Check that the model is loaded and try again.") from None
    except requests.exceptions.ConnectionError:
        raise OllamaError(
            f"Cannot reach Ollama at {cfg.ollama_url}. Start it with `ollama serve` and try again."
        ) from None
    except requests.exceptions.RequestException as exc:
        raise OllamaError(f"Ollama request failed: {exc.__class__.__name__}.") from exc

    if resp.status_code == 404 and "model" in resp.text.lower():
        raise OllamaError(
            f"Model '{cfg.ollama_model}' was not found. Install it with `ollama pull {cfg.ollama_model}`."
        )
    if resp.status_code != 200:
        raise OllamaError(f"Ollama returned an unexpected status ({resp.status_code}).")

    try:
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise OllamaError("Ollama returned a malformed response. Try again.") from exc

    if not content or not content.strip():
        raise OllamaError("Ollama returned an empty response. Try again.")

    return content.strip()
