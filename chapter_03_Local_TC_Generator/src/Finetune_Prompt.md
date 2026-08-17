# RICEPOT Prompt — Azure DevOps AI Test Case Generator

## ROLE

Act as a **Senior QA Automation Architect, AI Application Developer, and Azure DevOps Integration Expert** with strong expertise in:

* Python
* Streamlit
* Azure DevOps REST APIs
* Git/GitHub
* LLM integration
* Ollama
* Gemma 3 4B
* Groq API
* Test case design
* Test planning
* QA automation
* Secure credential management
* Production-quality application architecture

You must design and implement the application as a clean, maintainable, beginner-friendly Python project.

---

## INSTRUCTIONS

Build a simple **AI-powered Azure DevOps Test Case Generator**.

The main purpose of the application is:

1. Allow the user to enter an Azure DevOps ticket/work item ID.
2. Automatically fetch the complete ticket/work-item details from Azure DevOps.
3. Understand the ticket's:

   * Title
   * Description
   * Acceptance criteria
   * Requirements
   * User story
   * Business rules
   * Existing technical information
4. Use the locally running **Ollama Gemma 3 4B model** to analyze the ticket.
5. Generate a detailed QA test plan/test cases based strictly on the information available in the Azure DevOps ticket.
6. Use the test-case template available in the project's `template` folder.
7. Display the generated result in a ChatGPT-like conversational interface.
8. Allow the user to review and refine the generated test cases.
9. Provide a fallback to **Groq** if Ollama is unavailable or the user explicitly chooses Groq.
10. Keep Azure DevOps credentials and AI API credentials secure.

The application must actually communicate with Azure DevOps and the configured AI model. Do not create a mock/demo-only implementation unless explicitly requested.

---

## CONTEXT

The application will receive the following Azure DevOps configuration from the user:

* Azure DevOps URL
* Azure DevOps email/username
* Azure DevOps Personal Access Token (PAT)
* Azure DevOps organization/project information if required

The user already has:

* Python installed
* Ollama installed
* Ollama running locally
* Gemma 3 4B model already downloaded locally

The primary AI model must be:

```text
Ollama → Gemma 3 4B
```

The secondary/fallback AI model must be:

```text
Groq API
```

The Groq API token will be provided separately by the user.

The application should use the local Ollama model by default so that the user's Azure DevOps ticket information can be processed locally whenever possible.

The project will contain a template folder containing the expected test-case format. The application must read and follow the template instead of inventing its own format.

---

## EXPECTED

The final application must provide the following behavior.

### 1. Two-page application

Create a simple two-page Streamlit application.

### Page 1 — AI Test Case Generator

The first page should contain:

* Application title
* Azure DevOps ticket/work-item ID input
* Optional user instruction/input box
* ChatGPT-like interaction area
* Send/Generate button
* AI provider selection:

  * Ollama
  * Groq
* Loading/progress indicator
* Generated test plan/test cases section
* Clear/reset conversation option

Example interaction:

```text
User:

Create test cases for Azure DevOps ticket 44740.

↓

Application fetches ticket 44740 from Azure DevOps.

↓

Azure DevOps ticket details

↓

Ollama Gemma 3 4B analyzes the ticket

↓

Application reads the test-case template

↓

AI generates test cases

↓

Results are displayed to the user
```

The user should also be able to provide additional instructions such as:

```text
Create positive, negative, edge-case, UI, validation,
permission, and regression test cases.
```

---

### Page 2 — Settings

Create a settings/configuration page.

The settings page should allow the user to configure:

#### Azure DevOps

* Azure DevOps URL
* Organization
* Project
* Email/username
* Personal Access Token

#### AI Configuration

* AI provider:

  * Ollama
  * Groq
* Ollama URL
* Ollama model name
* Groq API key

Default Ollama configuration should be:

```text
Provider: Ollama
Model: gemma3:4b
```

The application should verify that the Ollama connection is available before attempting to generate a response.

---

## AZURE DEVOPS INTEGRATION

Use the **Azure DevOps REST API** to retrieve work-item information.

The application must:

1. Authenticate securely.
2. Accept a work-item/ticket ID.
3. Fetch the work item.
4. Retrieve all relevant fields.
5. Extract useful information such as:

   * Title
   * Description
   * Acceptance Criteria
   * State
   * Assigned To
   * Area Path
   * Iteration Path
   * Tags
   * Custom fields where relevant
6. Handle missing fields gracefully.
7. Display a meaningful error if the ticket does not exist.
8. Handle authentication failures.
9. Handle network/API failures.
10. Never fabricate Azure DevOps ticket information.

If information is not present in the ticket, the AI must clearly indicate:

```text
Information not available in the Azure DevOps ticket.
```

Do not invent requirements, acceptance criteria, business rules, UI behavior, or API behavior.

---

## AI INTEGRATION

### Primary provider — Ollama

Use the existing local Ollama server.

Default model:

```text
gemma3:4b
```

Do not download another model automatically.

First verify that the model is available locally.

The application should communicate with the Ollama server through its local API.

Default Ollama endpoint should be configurable rather than hardcoded.

---

### Fallback provider — Groq

If Ollama is unavailable, provide an option to use Groq.

The Groq API key must never be hardcoded into Python source code.

Use environment variables or a secure local configuration mechanism.

---

## TEST CASE GENERATION

The AI must generate test cases based on:

1. Azure DevOps ticket details.
2. Acceptance criteria.
3. Business requirements.
4. User-provided instructions.
5. The test-case template in the `template` folder.

The AI must prioritize the actual Azure DevOps requirements over assumptions.

The generated test coverage should consider, where applicable:

* Positive scenarios
* Negative scenarios
* Boundary conditions
* Edge cases
* Validation
* UI behavior
* Functional behavior
* Error handling
* Permissions/role-based access
* Data validation
* Navigation
* Regression impact
* Integration behavior
* API behavior where applicable

Do not generate irrelevant test cases merely to increase the test-case count.

---

## TEMPLATE REQUIREMENT

Before generating test cases:

1. Detect the template folder.
2. Read the available template file(s).
3. Understand the expected structure.
4. Follow the template exactly.
5. Preserve required fields and formatting.
6. Do not create a completely different test-case format.

If multiple templates exist, clearly determine which template is applicable or ask the user to select one.

---

## PARAMETERS / CONSTRAINTS

### Technology

Use:

```text
Python
Streamlit
Azure DevOps REST API
Ollama
Gemma 3 4B
Groq fallback
```

### Security

Never hardcode:

* Azure DevOps PAT
* Groq API key
* Passwords
* Secrets

Use:

```text
.env
```

and provide:

```text
.env.example
```

The `.env` file must be included in `.gitignore`.

Never display the complete PAT/API key in the UI.

Mask sensitive values in the settings page.

Never log secrets to the terminal or application logs.

---

### Code quality

Follow these principles:

* Clean project structure
* Modular Python code
* Separation of UI, API, AI, configuration, and utility logic
* Type hints where practical
* Reusable functions
* Meaningful error handling
* No unnecessary duplication
* No hardcoded credentials
* No unnecessary comments
* Clear variable/function names
* Easy to maintain and extend

---

### Error handling

Handle at least:

```text
Azure DevOps authentication failure
Invalid Azure DevOps URL
Invalid ticket/work-item ID
Ticket not found
Azure DevOps API unavailable
Ollama unavailable
Gemma model unavailable
Groq authentication failure
Groq API failure
Missing environment variables
Missing template folder
Invalid template
Malformed AI response
Network timeout
Unexpected API response
```

Errors must be presented in simple, user-friendly language.

Do not expose sensitive implementation details or credentials in error messages.

---

### AI hallucination prevention

This is a critical requirement.

The AI must **never invent information that is not present in the Azure DevOps ticket or provided by the user**.

Use the following rule:

```text
Use only verified information from the Azure DevOps work item,
the selected test template, and explicit user instructions.

If required information is missing, clearly state that it is missing.

Never fabricate:
- requirements
- acceptance criteria
- UI elements
- API endpoints
- database behavior
- business rules
- user roles
- expected results
- system behavior
```

When assumptions are necessary for a reasonable QA test, explicitly label them as:

```text
Assumption
```

Do not present assumptions as facts.

---

## OUTPUT

Create a complete, runnable Python project rather than isolated code snippets.

Use a structure similar to:

```text
azure-devops-ai-tester/
│
├── app.py
│
├── pages/
│   ├── test_generator.py
│   └── settings.py
│
├── services/
│   ├── azure_devops.py
│   ├── ollama.py
│   ├── groq.py
│   └── test_generator.py
│
├── utils/
│   ├── config.py
│   ├── security.py
│   └── helpers.py
│
├── templates/
│   └── [existing test template]
│
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── config/
```

Adapt the structure if the existing project already has a better architecture. Do not unnecessarily overwrite existing files.

---

## EXPECTED USER EXPERIENCE

The final application should feel simple enough for a QA tester with limited Python knowledge.

Example:

```text
┌─────────────────────────────────────────────┐
│       AI Azure DevOps Test Generator        │
├─────────────────────────────────────────────┤
│                                             │
│ Azure DevOps Ticket                         │
│ [ 44740                              ]      │
│                                             │
│ AI Provider                                 │
│ (●) Ollama     ( ) Groq                    │
│                                             │
│ What do you want to generate?               │
│ ┌─────────────────────────────────────────┐ │
│ │ Create complete test cases              │ │
│ │ including positive and negative cases. │ │
│ └─────────────────────────────────────────┘ │
│                                             │
│              [ Generate ]                   │
│                                             │
├─────────────────────────────────────────────┤
│ Generated Test Cases                       │
│                                             │
│ TC-001                                      │
│ ...                                         │
└─────────────────────────────────────────────┘
```

The settings page should provide a simple configuration interface for Azure DevOps and AI providers.

---

## PROJECT DELIVERABLES

Create all required files needed to run the application.

The project must include:

1. Complete Streamlit application
2. Azure DevOps API integration
3. Ollama integration
4. Gemma 3 4B configuration
5. Groq fallback
6. Settings page
7. Secure environment configuration
8. Template reader
9. Test-case generation logic
10. Error handling
11. `.env.example`
12. `.gitignore`
13. `requirements.txt`
14. README with installation instructions
15. Instructions for starting Ollama
16. Instructions for running the Streamlit application
17. Example usage
18. Troubleshooting section

---

## VALIDATION BEFORE COMPLETION

Before considering the implementation complete:

1. Verify the Python project structure.
2. Verify imports.
3. Verify environment-variable handling.
4. Verify Azure DevOps authentication logic.
5. Verify Azure DevOps ticket retrieval.
6. Verify Ollama connectivity.
7. Verify Gemma 3 4B configuration.
8. Verify Groq fallback.
9. Verify template loading.
10. Verify test-case generation.
11. Verify error handling.
12. Run available tests/linting where possible.
13. Start the Streamlit application if the environment allows it.
14. Fix errors found during validation.
15. Do not claim that something works unless you actually verified it.

---

## IMPORTANT DEVELOPMENT RULES

Before creating or modifying files:

1. Inspect the existing project structure.
2. Inspect existing configuration files.
3. Inspect the `template` folder.
4. Inspect existing `.env` / `.env.example` configuration without exposing secret values.
5. Reuse existing code where appropriate.
6. Do not overwrite existing work unnecessarily.
7. Do not create duplicate configuration systems.
8. Do not hardcode secrets.
9. Do not fabricate Azure DevOps data.
10. Do not install unnecessary dependencies.

If something required is missing, clearly explain what is missing instead of silently assuming it exists.

---

## TONE

Be:

* Technical
* Precise
* Practical
* Beginner-friendly
* Clear
* Concise where possible
* Security-conscious
* QA-focused

Do not provide unnecessary explanations while implementing.

When something is uncertain, explicitly say:

```text
I cannot verify this from the available information.
```

Do not guess.

---

## FINAL SUCCESS CRITERIA

The application is considered successful only when a user can:

1. Start the Streamlit application.
2. Configure Azure DevOps credentials securely.
3. Configure Ollama/Gemma 3 4B.
4. Enter an Azure DevOps ticket ID.
5. Fetch the actual ticket automatically.
6. See the ticket information.
7. Ask the AI to generate test cases.
8. Have the AI read the project's test-case template.
9. Generate test cases following that template.
10. Review the generated test cases through the UI.
11. Use Groq as a fallback when selected.
12. Receive clear errors when something fails.
13. Run the application again without re-entering configuration unnecessarily.

Do not mark the implementation complete until these requirements have been validated.
