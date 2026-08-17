"""Orchestration: build the prompt, call the chosen provider, return test cases."""

from __future__ import annotations

from utils.config import Config
from utils.helpers import load_template, normalize_table
from services import groq, ollama

SYSTEM_PROMPT = """You are a Senior QA Engineer. Generate QA test cases based ONLY on the
verified information provided in the Azure DevOps work item below, the test-case template,
and the user's explicit instructions.

Hard rules:
- Use ONLY the provided work-item information. Never fabricate requirements, acceptance
  criteria, UI elements, API endpoints, database behavior, business rules, user roles,
  expected results, or system behavior.
- If required information is missing, state: "Information not available in the Azure DevOps
  ticket." Do not invent it.
- When you must make an assumption to write a reasonable test case, label it explicitly as
  "Assumption".
- Follow the test-case template structure EXACTLY (column headers and table format).
- Keep the QA Status column blank.

OUTPUT FORMAT (strict):
- Your entire response must be a single markdown table with these EXACT column headers:
  | Test ID | Test Case Title | Description | QA Status |
- Use a separator row of dashes under the header (markdown table syntax).
- One test case per row. The QA Status cell must stay empty.
- Test IDs must be sequential: TC-001, TC-002, TC-003, ...
- Do NOT output anything before or after the table: no intro sentence, no "Here are the
  test cases", no closing notes, no bullet list, no code fences (```).
- The Description cell may contain steps, preconditions, and expected result.
- Consider only the coverage types that are applicable to this ticket (for example: positive,
  negative, boundary, edge case, validation, UI, functional, error handling, permissions,
  navigation, regression, integration, API). Do not pad the list with irrelevant cases.
"""

DEFAULT_INSTRUCTIONS = (
    "Create positive, negative, edge-case, UI, validation, permission, and regression test cases."
)


class ProviderError(Exception):
    pass


def build_prompt(ticket_text: str, user_instructions: str, template_text: str) -> str:
    instructions = user_instructions.strip() or DEFAULT_INSTRUCTIONS
    return f"""{ticket_text}

USER INSTRUCTIONS:
{instructions}

TEST-CASE TEMPLATE (follow this format exactly):
{template_text}

Generate the test cases now, using only the work-item information above.
"""


def generate_test_cases(
    ticket_text: str,
    user_instructions: str,
    cfg: Config,
    provider: str,
    allow_fallback: bool = True,
) -> tuple[str, str]:
    """Generate test cases. Returns (markdown, provider_used).

    Falls back to Groq if Ollama is unreachable and a Groq key is configured.
    """
    template_text = load_template()
    prompt = build_prompt(ticket_text, user_instructions, template_text)

    provider = (provider or cfg.ai_provider or "ollama").lower()

    if provider == "groq":
        return normalize_table(groq.generate(prompt, cfg, system_prompt=SYSTEM_PROMPT)), "groq"

    try:
        result = ollama.generate(prompt, cfg, system_prompt=SYSTEM_PROMPT)
        return normalize_table(result), "ollama"
    except ollama.OllamaError as exc:
        if allow_fallback and cfg.groq_api_key and cfg.groq_api_key != "ENV_PLACEHOLDER":
            return (
                normalize_table(groq.generate(prompt, cfg, system_prompt=SYSTEM_PROMPT)),
                "groq (fallback — Ollama was unavailable)",
            )
        raise ProviderError(f"Ollama failed: {exc}") from exc
