"""Configuration loading, validation, and persistence for the app."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import dotenv_values, load_dotenv, set_key

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

DEFAULTS = {
    "AZDO_URL": "https://dev.azure.com",
    "AZDO_ORG": "",
    "AZDO_PROJECT": "",
    "AZDO_EMAIL": "",
    "AZDO_PAT": "",
    "AI_PROVIDER": "ollama",
    "OLLAMA_URL": "http://localhost:11434",
    "OLLAMA_MODEL": "gemma3:4b",
    "GROQ_API_KEY": "",
}

ALL_KEYS = set(DEFAULTS)


@dataclass
class Config:
    azdo_url: str = ""
    azdo_org: str = ""
    azdo_project: str = ""
    azdo_email: str = ""
    azdo_pat: str = ""
    ai_provider: str = "ollama"
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "gemma3:4b"
    groq_api_key: str = ""


def load_config() -> Config:
    """Load .env values, applying defaults for anything missing."""
    load_dotenv(ENV_PATH, override=False)
    values = {**DEFAULTS, **dotenv_values(ENV_PATH)}
    values = {k: (v or "").strip() for k, v in values.items()}
    return Config(
        azdo_url=values["AZDO_URL"],
        azdo_org=values["AZDO_ORG"],
        azdo_project=values["AZDO_PROJECT"],
        azdo_email=values["AZDO_EMAIL"],
        azdo_pat=values["AZDO_PAT"],
        ai_provider=(values["AI_PROVIDER"] or "ollama").lower(),
        ollama_url=values["OLLAMA_URL"],
        ollama_model=values["OLLAMA_MODEL"],
        groq_api_key=values["GROQ_API_KEY"],
    )


def validate_config(cfg: Config) -> list[str]:
    """Return a list of human-readable problems; empty means configuration is OK."""
    problems: list[str] = []

    if not cfg.azdo_url or cfg.azdo_url == "ENV_PLACEHOLDER":
        problems.append("Azure DevOps URL is not set.")
    elif "ENV_PLACEHOLDER" in cfg.azdo_url:
        problems.append("Azure DevOps URL still contains a placeholder value.")
    elif not (cfg.azdo_url.startswith("https://") or cfg.azdo_url.startswith("http://")):
        problems.append("Azure DevOps URL must start with http:// or https://.")

    org_required = "dev.azure.com" in cfg.azdo_url
    if org_required and (not cfg.azdo_org or cfg.azdo_org == "ENV_PLACEHOLDER"):
        problems.append("Azure DevOps organization is not set.")
    if not cfg.azdo_project or cfg.azdo_project == "ENV_PLACEHOLDER":
        problems.append("Azure DevOps project is not set.")
    if not cfg.azdo_email or cfg.azdo_email == "ENV_PLACEHOLDER":
        problems.append("Azure DevOps email is not set.")
    if not cfg.azdo_pat or cfg.azdo_pat == "ENV_PLACEHOLDER":
        problems.append("Azure DevOps PAT is not set.")

    if cfg.ai_provider not in {"ollama", "groq"}:
        problems.append(f"AI provider '{cfg.ai_provider}' is not supported (use 'ollama' or 'groq').")

    if cfg.ai_provider == "groq" and (not cfg.groq_api_key or cfg.groq_api_key == "ENV_PLACEHOLDER"):
        problems.append("Groq API key is not set (required when provider is Groq).")

    if not cfg.ollama_url:
        problems.append("Ollama URL is not set.")

    return problems


def save_env(updates: dict) -> None:
    """Persist key/value pairs to .env, preserving existing keys and secrets."""
    ENV_PATH.parent.mkdir(parents=True, exist_ok=True)
    for key, value in updates.items():
        if key in ALL_KEYS and value is not None and value != "":
            set_key(str(ENV_PATH), key, str(value))


def test_ollama_connection(url: str, model: Optional[str] = None) -> tuple[bool, str]:
    """Check that the Ollama server is reachable and, if given, that the model exists."""
    import requests

    try:
        resp = requests.get(f"{url.rstrip('/')}/api/tags", timeout=5)
        resp.raise_for_status()
        models = [m.get("name", "") for m in resp.json().get("models", [])]
        if model:
            matches = [m for m in models if m == model or m.startswith(model + ":")]
            if not matches:
                return False, f"Model '{model}' is not installed locally (run `ollama pull {model}`)."
        return True, "Ollama is running and reachable."
    except requests.exceptions.RequestException as exc:
        return False, f"Cannot reach Ollama at {url}: {exc.__class__.__name__}"


def test_azure_connection(cfg: Config) -> tuple[bool, str]:
    """Check Azure DevOps connectivity by fetching the configured project."""
    from services.azure_devops import fetch_project_info

    try:
        info = fetch_project_info(cfg)
        return True, f"Connected to project '{info.get('name', cfg.azdo_project)}'."
    except Exception as exc:
        return False, str(exc)
