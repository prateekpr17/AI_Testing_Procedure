# Implementation Plan — AI Azure DevOps Test Case Generator

## 1. Goal

Build a complete, runnable **Streamlit** application inside `chapter_03_Local_TC_Generator/` that:

1. Lets the user enter an Azure DevOps ticket/work-item ID.
2. Fetches real ticket details via the Azure DevOps REST API (Basic auth, PAT).
3. Sends the ticket details + test template to an LLM to generate QA test cases.
4. Primary LLM: local **Ollama** (`gemma3:4b`). Fallback: **Groq API**.
5. Follows the existing test-case template format (markdown table).
6. Keeps all credentials in `.env` (never hardcoded, never displayed in full).
7. Security Rule:
Never expose, share, commit, or upload the `.env` file. It may contain sensitive credentials, API keys, tokens, and secrets.

Two-page layout (per Finetune_Prompt.md):
- **Page 1 — Test Generator**: ticket ID input, instruction box, provider radio (Ollama/Groq), Generate button, chat-like history, clear conversation.
- **Page 2 — Settings**: Azure DevOps URL / Organization / Project / Email / PAT + AI provider / Ollama URL / Ollama model / Groq API key, with masked secret fields, "Test connection" buttons, Save to `.env`.

## 2. Current State (explored)

| Item | State |
|---|---|
| `chapter_03_Local_TC_Generator/templates/` | **Empty** — no template file present |
| `chapter_03_Local_TC_Generator/src/` | `Finetune_Prompt.md` (this prompt), `Prompt.md` (empty), `AppSs (2).png` (wireframe) |
| Real test template | Exists at `chapter_02_Prompt_Eng/prompt_templates/prompt_Templates/testCaseCreator.md` (markdown table: Test ID / Test Case Title / Description / QA Status) |
| Root `.gitignore` | Already ignores `.env` — no change needed at root |
| Root `README.md` | Exists; will not be touched unless user asks |

**Decisions made:**
- Target the **two-page** layout (user confirmed), not the side-by-side wireframe.
- Use **real credentials** from the `.env` the user will paste (user confirmed) — plan leaves `ENV_PLACEHOLDER` tokens for the user to fill, or real values get substituted when the user shares the file before implementation.
- Reuse the existing `testCaseCreator.md` template by **copying** it into `chapter_03_Local_TC_Generator/templates/` so the app's template folder is self-contained. The app reads whatever file is in its own `templates/` folder at runtime.

## 3. Target Project Structure

```
chapter_03_Local_TC_Generator/
└── src/
    ├── pages/
    ├── Application_Screenshot.jpg
    ├── Finetune_Prompt.md
    ├── Prompt.md
    ├── app.py
    ├── config_store.py
    ├── jira_client.py
    ├── llm_client.py
    ├── plan.md
    └── requirements.txt

Only add files; do not modify existing files outside this folder.

## 4. Environment & Config

`.env` keys (used by `utils/config.py`):

```
AZDO_ORG=ENV_PLACEHOLDER
AZDO_PROJECT=ENV_PLACEHOLDER
AZDO_URL=https://dev.azure.com/ENV_PLACEHOLDER
AZDO_EMAIL=ENV_PLACEHOLDER
AZDO_PAT=ENV_PLACEHOLDER
AI_PROVIDER=ollama
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=gemma3:4b
GROQ_API_KEY=ENV_PLACEHOLDER
```

Notes:
- User will paste real values into `.env` before/at implementation start; implementation does NOT hardcode any of them.
- `.env.example` ships with the same keys and placeholder values, committed to git.
- `utils/config.py` uses `python-dotenv` to load `.env`, exposes a `Config` dataclass with `masked()` variants, and `save_env(updates)` writes back only non-secret display values (secrets stay write-only via `st.text_input(type="password")`).
- Sensitive values are **never logged**; logs only reference keys.

## 5. Components & Behavior

### 5.1 `utils/config.py`
- `load_config() -> Config` — reads `.env` via `dotenv`, applies defaults (`OLLAMA_URL`, `OLLAMA_MODEL=gemma3:4b`, `AI_PROVIDER=ollama`).
- `validate_config(cfg) -> list[str]` — returns list of missing/invalid settings (empty = OK).
- `save_env(updates: dict)` — persists key/value pairs to `.env`, preserving other keys.
- `test_ollama_connection(url, model)` / `test_azure_connection(cfg)` — lightweight connectivity checks reused by settings page and generator.

### 5.2 `services/azure_devops.py`
- `fetch_work_item(work_item_id, cfg) -> dict` using `requests`.
  - URL: `{AZDO_URL}/{AZDO_ORG}/{AZDO_PROJECT}/_apis/wit/workitems/{id}?api-version=7.1-preview.3`
  - Auth: HTTP Basic with `email` + PAT.
  - Extract fields: Title, Description, Acceptance Criteria, State, Assigned To, Area Path, Iteration Path, Tags, Repro Steps, custom fields.
  - Raise typed exceptions: `AzureAuthError`, `WorkItemNotFoundError`, `AzureApiError`, `AzureNetworkError`.
- `format_ticket_for_prompt(work_item) -> str` — clean text summary; missing fields → `Information not available in the Azure DevOps ticket.`

### 5.3 `services/ollama.py` + `services/groq.py`
- Thin wrappers over the OpenAI-compatible endpoints:
  - Ollama: `{OLLAMA_URL}/v1/chat/completions` (model `gemma3:4b`).
  - Groq: `https://api.groq.com/openai/v1/chat/completions` (model `llama-3.3-70b-versatile` — **confirm model name with user before implementation**; falls back to a documented default if unspecified).
- Both expose `generate(prompt: str, cfg) -> str` and raise typed exceptions on auth failure, network timeout, malformed JSON, empty content.

### 5.4 `services/test_generator.py`
- `generate_test_cases(ticket_text, user_instructions, template_text, cfg, provider) -> str`
- Builds the system prompt:
  - ROLE (Senior QA Engineer), anti-hallucination constraints (only verified ticket info, label missing data as "Not specified"/"Information not available in the Azure DevOps ticket.", mark assumptions explicitly).
  - Injects the template (from `templates/` folder) and instructs the model to follow its exact structure.
  - Coverage guidance (positive, negative, boundary, edge, validation, UI, permissions, regression) — only where applicable, no padding.
- Calls Ollama (default) or Groq (fallback), with automatic fallback to Groq when Ollama is unreachable **only if the user has configured a Groq key and the UI shows the fallback happened**.
- Returns raw markdown; failures map to user-friendly messages.

### 5.5 `utils/helpers.py`
- `load_template() -> str` — reads first `.md`/`.txt` file in `templates/`; raises `TemplateNotFoundError` if folder empty.
- `render_markdown(text)` — `st.markdown` wrapper; sanitize/escape code fences.
- `format_error(exc) -> str` — user-friendly, no secrets, no stack traces.

### 5.6 `pages/test_generator.py`
- Sidebar or top controls: provider radio (Ollama / Groq), ticket ID input, instruction text area ("Create positive, negative, edge-case, UI, validation, permission, and regression test cases."), **Generate** button.
- Chat-like history stored in `st.session_state["history"]` (list of `(role, content)`); messages rendered as user/AI bubbles with `st.chat_message`.
- On Generate: validate config → fetch ticket → show ticket summary → load template → call provider (with spinner + progress note) → append AI response → `st.markdown` the table.
- "Clear conversation" button resets history.
- Shows which provider was used and whether fallback occurred.

### 5.7 `pages/settings.py`
- Azure DevOps section: URL, Organization, Project, Email, PAT (password input).
- AI section: provider select, Ollama URL, Ollama model, Groq API key (password input).
- "Save Settings" → `save_env()`; empty secret fields keep existing values (no accidental wiping).
- "Test Azure DevOps connection" and "Test Ollama connection" buttons with status messages.
- Secret fields rendered masked; never echo full values.

### 5.8 `app.py`
- `st.set_page_config(...)`, loads config, seeds session state, defines the two pages via `st.navigation`/`st.Page` (or `pages/` directory auto-discovery — pick the simpler supported pattern for the installed Streamlit version and note it in README).

### 5.9 `templates/testCaseCreator.md`
- Copy of `chapter_02_Prompt_Eng/prompt_templates/prompt_Templates/testCaseCreator.md` so the app is self-contained; the model is told to follow this format exactly (table: Test ID | Test Case Title | Description | QA Status, QA Status blank).

## 6. Error Handling Matrix (from the prompt)

| Case | Handling |
|---|---|
| AZDO auth failure | 401 → "Azure DevOps authentication failed. Check your email/PAT in Settings." |
| Invalid AZDO URL / org / project | Config validation on save + clear message |
| Invalid ticket ID | Local validation: must be numeric |
| Ticket not found | 404 → "Ticket {id} not found in {project}." |
| AZDO API unavailable / network | Retry once, then friendly network error |
| Ollama unavailable | Suggest starting Ollama (`ollama serve`), offer Groq fallback |
| Gemma model unavailable | `ollama pull gemma3:4b` hint (no auto-download) |
| Groq auth failure / API failure | Friendly message, check key in Settings |
| Missing env vars | Settings page highlights missing fields |
| Missing template folder / invalid template | "Template folder is empty or missing — add a template file to templates/." |
| Malformed AI response / network timeout / unexpected response | Friendly message; retry option |

All messages: plain language, no internal details, no credentials, no stack traces.

## 7. Verification Plan

1. `python -m py_compile app.py pages/*.py services/*.py utils/*.py` — imports/syntax clean.
2. `pip install -r requirements.txt` (streamlit, requests, python-dotenv; keep minimal — no unnecessary deps).
3. Confirm `.env` present and gitignored: `git check-ignore .env`.
4. Unit-style smoke check (if environment allows): `python -c "from utils.config import load_config; ..."`.
5. Live checks (user's machine):
   - `curl {OLLAMA_URL}/v1/models` → gemma3:4b listed.
   - Settings page: "Test Azure DevOps connection" and "Test Ollama connection" both succeed.
   - Generate for a real ticket ID (e.g., user's example ticket 44740) → ticket summary shows, AI table output matches the template columns.
   - Toggle provider to Groq → works with Groq key.
   - Force Ollama off → graceful fallback message.
6. `streamlit run app.py` — start and manually verify both pages; fix errors found.
7. Do not claim anything works unless actually verified (per prompt rule 15).

## 8. Open Questions (resolve before/during implementation)

1. **Groq model name** — prompt doesn't specify one; will confirm (e.g., `llama-3.3-70b-versatile`) or make it a Settings field.
2. **Real `.env` values** — user will paste before implementation; plan uses placeholders until then.
3. **Streamlit navigation** — use `st.navigation`/`st.Page` if the installed Streamlit is ≥1.36, else classic `pages/` auto-discovery; README notes the requirement.

## 9. Out of Scope

- No mock/demo mode (must hit real AZDO + real model).
- No auto-download of Ollama models.
- No changes to root `README.md`, `.gitignore`, or files in chapter_01/chapter_02.
