# AI Azure DevOps Test Case Generator

A two-page **Streamlit** app that fetches a real Azure DevOps work item via the REST API, sends the ticket details plus the project's test-case template to an LLM, and generates QA test cases in the template's format.

- **Primary LLM:** local Ollama (`gemma3:4b`)
- **Fallback LLM:** Groq API (`openai/gpt-oss-120b`, configurable via `GROQ_MODEL`)
- **Template:** read at runtime from the `templates/` folder (see `templates/testCaseCreator.md`)

## Requirements

- Python 3.10+
- [Ollama](https://ollama.com/) installed and running, with the model pulled:
  ```bash
  ollama pull gemma3:4b
  ```
- An Azure DevOps organization + project and a Personal Access Token (PAT) with **Work Items read** scope.
- (Optional) A [Groq](https://console.groq.com/) API key for the fallback provider.

## Setup

```bash
cd src
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt

copy .env.example .env        # Windows
# then edit .env and fill in your real values
```

`.env` keys:

| Key | Description |
|---|---|
| `AZDO_URL` | Base URL. `https://dev.azure.com` (org in `AZDO_ORG`) **or** `https://<org>.visualstudio.com` (org embedded; `AZDO_ORG` optional) |
| `AZDO_ORG` | Organization name (only required when using `dev.azure.com`) |
| `AZDO_PROJECT` | Project name (a full project URL is also accepted) |
| `AZDO_EMAIL` | Account email used with the PAT |
| `AZDO_PAT` | Personal Access Token (never committed) |
| `AI_PROVIDER` | `ollama` (default) or `groq` |
| `OLLAMA_URL` | `http://localhost:11434` |
| `OLLAMA_MODEL` | `gemma3:4b` |
| `GROQ_API_KEY` | Groq key (only needed for Groq provider) |
| `GROQ_MODEL` | *(optional)* Groq model, default `openai/gpt-oss-120b` |
| `OLLAMA_TIMEOUT` | *(optional)* Ollama request timeout in seconds, default `600` |
| `GROQ_TIMEOUT` | *(optional)* Groq request timeout in seconds, default `300` |

## Run

```bash
streamlit run app.py
```

Open the URL Streamlit prints (default `http://localhost:8501`).

**Page 1 — Test Generator:** enter a work item ID (e.g. `44740`), pick a provider (Ollama/Groq), optionally type extra instructions (e.g. *"Create positive, negative, edge-case, UI, validation, permission, and regression test cases."*), and press **Generate**. The ticket summary is fetched and shown, then the AI response (in the template's table format) is rendered in a chat-like history. Use **Clear conversation** to reset.

**Page 2 — Settings:** configure Azure DevOps URL/org/project/email/PAT and the AI provider. Secret fields are masked and never echoed in full. **Save Settings** writes to `.env` (empty secret fields keep their existing values). Use **Test connection** buttons to verify Azure DevOps and Ollama before generating.

## Troubleshooting

| Problem | Fix |
|---|---|
| `Ollama is not running` | Start Ollama (`ollama serve`) and check `http://localhost:11434`. |
| `model not found` | `ollama pull gemma3:4b` (the app never downloads models automatically). |
| `Azure DevOps authentication failed` | Verify email/PAT in Settings; PAT needs **Work Items read** scope. |
| `Ticket not found` | Confirm the ID and the project in Settings. |
| `Groq API error` | Check `GROQ_API_KEY` in Settings. |
| App can't find `.env` | Run from the `src/` folder (`streamlit run app.py`); `.env` lives there. |

## Project structure

```
src/
├── app.py                    # entry point
├── pages/
│   ├── test_generator.py     # Page 1
│   └── settings.py           # Page 2
├── services/
│   ├── azure_devops.py       # work item fetch + formatting
│   ├── ollama.py             # Ollama /v1 chat completions
│   ├── groq.py               # Groq chat completions
│   └── test_generator.py     # orchestration + prompt building
├── utils/
│   ├── config.py             # .env load/save, validation, connection checks
│   ├── security.py           # masking/redaction
│   └── helpers.py            # template loading, markdown, error formatting
└── templates/
    └── testCaseCreator.md    # copied from chapter_02
```

## Notes

- Credentials are only ever read from `.env` (gitignored) or typed into the masked Settings fields — never hardcoded, logged, or displayed in full.
- The AI is constrained to ticket data only; missing information is labeled `Information not available in the Azure DevOps ticket.` and assumptions are marked `Assumption`.
- Only files in this `src/` folder are touched by this project.
