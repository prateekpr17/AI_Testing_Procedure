"""Page 1 — AI Test Case Generator."""

from __future__ import annotations

import streamlit as st

from services.azure_devops import (
    AzureAuthError,
    AzureNetworkError,
    AzureApiError,
    WorkItemNotFoundError,
    fetch_work_item,
    format_ticket_for_prompt,
)
from services.test_generator import generate_test_cases
from utils.config import Config, load_config, validate_config
from utils.helpers import render_markdown

MISSING = "Information not available in the Azure DevOps ticket."


def _append(role: str, content: str) -> None:
    st.session_state["history"].append({"role": role, "content": content})


def _ticket_summary(work_item: dict) -> str:
    fields = work_item.get("fields", {})
    title = fields.get("System.Title", MISSING)
    state = fields.get("System.State", MISSING)
    assigned = fields.get("System.AssignedTo", MISSING)
    return f"**Work item {work_item.get('id')}** — {title}\n\n- **State:** {state}\n- **Assigned To:** {assigned}"


def main() -> None:
    st.title("🧪 AI Azure DevOps Test Generator")

    if "history" not in st.session_state:
        st.session_state["history"] = []

    cfg: Config = load_config()
    problems = validate_config(cfg)
    if problems:
        with st.expander("⚠️ Configuration incomplete — open Settings", expanded=True):
            for problem in problems:
                st.write(f"- {problem}")

    with st.form("generator_form"):
        ticket_id = st.text_input("Azure DevOps Ticket / Work Item ID", placeholder="e.g. 44740")
        provider = st.radio(
            "AI Provider",
            options=["ollama", "groq"],
            index=0 if cfg.ai_provider != "groq" else 1,
            horizontal=True,
            help="Ollama runs locally (default). Groq is the cloud fallback.",
        )
        instructions = st.text_area(
            "What do you want to generate?",
            value="Create positive, negative, edge-case, UI, validation, permission, and regression test cases.",
            height=100,
        )
        submitted = st.form_submit_button("Generate", type="primary")

    col1, col2 = st.columns([1, 6])
    with col1:
        if st.button("Clear conversation", use_container_width=True):
            st.session_state["history"] = []
            st.rerun()

    if submitted:
        if not ticket_id or not ticket_id.strip().isdigit():
            st.error("Please enter a valid numeric work item ID.")
        elif problems:
            st.error("Fix the configuration issues in Settings before generating.")
        else:
            _run_generation(cfg, ticket_id.strip(), provider, instructions)

    for message in st.session_state["history"]:
        with st.chat_message(message["role"]):
            render_markdown(message["content"])


def _run_generation(cfg: Config, ticket_id: str, provider: str, instructions: str) -> None:
    _append("user", f"Create test cases for Azure DevOps ticket {ticket_id}.")

    status = st.status("Fetching ticket from Azure DevOps…", expanded=True)
    try:
        work_item = fetch_work_item(ticket_id, cfg)
    except (AzureAuthError, AzureNetworkError, AzureApiError, WorkItemNotFoundError) as exc:
        status.update(label="Fetch failed", state="error")
        _append("assistant", f"❌ {exc}")
        return

    status.update(label="Ticket fetched", state="running")
    status.write(f"Fetched work item {work_item.get('id')} — {work_item.get('fields', {}).get('System.Title', MISSING)}")
    _append("user", f"Ticket summary:\n{_ticket_summary(work_item)}")

    status.update(label="Generating test cases…", state="running")
    status.write(f"Provider: **{provider}**")
    try:
        ticket_text = format_ticket_for_prompt(work_item)
        result, provider_used = generate_test_cases(
            ticket_text, instructions, cfg, provider=provider
        )
    except Exception as exc:
        status.update(label="Generation failed", state="error")
        _append("assistant", f"❌ {exc}")
        return

    status.update(label=f"Generated with {provider_used}", state="complete")
    _append("assistant", result)


main()
