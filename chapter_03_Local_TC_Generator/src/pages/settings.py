"""Page 2 — Settings: Azure DevOps and AI provider configuration."""

from __future__ import annotations

import streamlit as st

from utils.config import (
    Config,
    load_config,
    save_env,
    test_azure_connection,
    test_ollama_connection,
    validate_config,
)
from utils.security import mask_secret
from services.azure_devops import _project_name


def _text_input(label: str, key: str, cfg: Config, secret: bool = False) -> str:
    current = getattr(cfg, key)
    if key == "azdo_project":
        current = _project_name(cfg)
    value = "" if secret else current
    help_text = "Leave blank to keep the existing value." if secret and current else None
    return st.text_input(
        label,
        value=value,
        type="password" if secret else "default",
        key=f"settings_{key}",
        help=help_text,
    )


def main() -> None:
    st.title("⚙️ Settings")

    cfg: Config = load_config()

    st.subheader("Azure DevOps")
    col1, col2 = st.columns(2)
    with col1:
        azdo_url = _text_input("Azure DevOps URL", "azdo_url", cfg)
        azdo_project = _text_input("Project", "azdo_project", cfg)
        azdo_email = _text_input("Email / Username", "azdo_email", cfg)
    with col2:
        azdo_org = _text_input("Organization", "azdo_org", cfg)
        if cfg.azdo_pat:
            st.info(f"PAT is set (starts with {mask_secret(cfg.azdo_pat)}). Leave blank to keep it.")
        azdo_pat = st.text_input(
            "Personal Access Token", type="password", key="settings_azdo_pat",
            help="Leave blank to keep the existing value." if cfg.azdo_pat else None,
        )

    st.subheader("AI Configuration")
    provider = st.radio(
        "AI Provider",
        options=["ollama", "groq"],
        index=0 if cfg.ai_provider != "groq" else 1,
        horizontal=True,
        key="settings_provider",
    )
    col1, col2 = st.columns(2)
    with col1:
        ollama_url = _text_input("Ollama URL", "ollama_url", cfg)
        ollama_model = _text_input("Ollama Model", "ollama_model", cfg)
    with col2:
        if cfg.groq_api_key:
            st.info(f"Groq key is set (starts with {mask_secret(cfg.groq_api_key)}). Leave blank to keep it.")
        groq_key = st.text_input(
            "Groq API Key", type="password", key="settings_groq_key",
            help="Leave blank to keep the existing value." if cfg.groq_api_key else None,
        )

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Save Settings", type="primary", use_container_width=True):
            updates = {
                "AZDO_URL": azdo_url.strip(),
                "AZDO_ORG": azdo_org.strip(),
                "AZDO_PROJECT": azdo_project.strip(),
                "AZDO_EMAIL": azdo_email.strip(),
                "AI_PROVIDER": provider,
                "OLLAMA_URL": ollama_url.strip(),
                "OLLAMA_MODEL": ollama_model.strip(),
            }
            if azdo_pat.strip():
                updates["AZDO_PAT"] = azdo_pat.strip()
            if groq_key.strip():
                updates["GROQ_API_KEY"] = groq_key.strip()

            save_env(updates)
            st.success("Settings saved to .env.")

    with col2:
        if st.button("Test Azure DevOps connection", use_container_width=True):
            with st.spinner("Testing Azure DevOps…"):
                ok, message = test_azure_connection(cfg)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

    with col3:
        if st.button("Test Ollama connection", use_container_width=True):
            with st.spinner("Testing Ollama…"):
                ok, message = test_ollama_connection(cfg.ollama_url, cfg.ollama_model)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

    st.divider()
    remaining = validate_config(cfg)
    if remaining:
        st.warning("Configuration is not complete yet:")
        for problem in remaining:
            st.write(f"- {problem}")
    else:
        st.success("Configuration looks complete.")

    st.caption("Secrets are stored only in the local `.env` file and are never displayed in full.")


main()
