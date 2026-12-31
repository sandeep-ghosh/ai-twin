# AI Twin

A personal **Digital Twin** AI chatbot built with **Gradio** and **OpenRouter**. Visitors can ask questions about your career, background, skills, and experience grounded in your LinkedIn profile and a short summary bio. When a visitor wants to get in touch or asks something outside the provided context, the assistant invokes tools to notify you via **Pushover**.

## Features

- **Grounded Personal Context** — Combines a short bio (`bio.txt`) with extracted text from your LinkedIn profile PDF (`profile.pdf`) to build the system prompt (`persona.py`).
- **OpenRouter Integration** — Uses the `openai` Python SDK pointed at `https://openrouter.ai/api/v1` with `openai/gpt-6.1-terra` (`server.py`).
- **Tool Calling & Pushover Alerts** — Automatically handles LLM tool calls in a loop (`actions.py`):
  - `save_contact_info` — Captures a visitor's `email` (required) along with optional `name` and `notes`, then sends a Pushover push notification.
  - `log_unanswered_query` — Logs any question the twin couldn't answer and sends a Pushover notification so you can fill in gaps in your profile context.
- **Custom Gradio UI** — Styled chat interface (`theme.py`) featuring the **Midnight Slate** theme (bioluminescent teal, electric indigo, and warm coral), automatic dark/light mode support, subtle ambient gradients, sharp architectural borders, example prompts, mobile responsiveness, and automatic input refocusing.

## Project Structure

| File | Tracked in Git | Purpose |
| --- | --- | --- |
| `server.py` | Yes | Entry point; configures OpenRouter client, runs the chat + tool-calling loop, and launches the Gradio `ChatInterface`. |
| `persona.py` | Yes | Reads `profile.pdf` and `bio.txt` at startup and constructs `SYSTEM_INSTRUCTIONS`. |
| `actions.py` | Yes | Defines OpenAI-format tool schemas, Pushover notification helper, and `dispatch_actions()`. |
| `theme.py` | Yes | Defines `PROMPT_STARTERS`, `THEME_CSS` (Midnight Slate theme, dark & light mode), and `THEME_JS` (page title + input auto-focus). |
| `bio.txt` | Yes | Short personal intro injected into the system prompt. |
| `pyproject.toml` | Yes | Project metadata and dependencies (`gradio`, `openai`, `pypdf`, `python-dotenv`, `requests`). |
| `uv.lock` | Yes | Locked dependency versions for reproducible installs with `uv`. |
| `LICENSE` | Yes | Apache License 2.0. |
| `profile.pdf` | **No** (`.gitignore`) | Exported LinkedIn profile PDF read by `persona.py` (required locally). |
| `.env` | **No** (`.gitignore`) | Secret API keys and Pushover credentials (required locally). |

## Files in `.gitignore`

The following files and directories are excluded from version control in [`.gitignore`](.gitignore):

- `profile.pdf` — Contains personal career data from your LinkedIn profile. You must provide your own copy in the project root before running the app.
- `.env` — Contains sensitive credentials (`OPENROUTER_API_KEY`, `PUSHOVER_USER`, `PUSHOVER_TOKEN`). Never commit this file.
- `.venv/` — Local Python virtual environment.
- `__pycache__/` — Automatically generated Python bytecode cache directories.

## Prerequisites

- **Python** `>= 3.11`
- An **OpenRouter** API key ([openrouter.ai](https://openrouter.ai/))
- A **Pushover** account with a User Key and an Application API Token ([pushover.net](https://pushover.net/))
- A PDF export of your **LinkedIn** profile

## Setup

### 1. Clone and install dependencies

Using [`uv`](https://docs.astral.sh/uv/) (recommended, uses `uv.lock`):

```bash
uv sync
```

Or using standard `venv` + `pip`:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install gradio openai pypdf python-dotenv requests
```

### 2. Create the `.env` file

Create a `.env` file in the root directory with the following variables (unquoted, with **no spaces** around `=`):

```env
OPENROUTER_API_KEY=sk-or-v1-your-openrouter-api-key
PUSHOVER_USER=your-30-char-pushover-user-key
PUSHOVER_TOKEN=your-30-char-pushover-app-token
```

| Variable | Format / Value | Where to Get It |
| --- | --- | --- |
| `OPENROUTER_API_KEY` | Starts with `sk-or-v1-...` (no quotes) | OpenRouter dashboard → **API Keys** |
| `PUSHOVER_USER` | 30-character alphanumeric user key (no quotes) | Pushover dashboard → **Your User Key** |
| `PUSHOVER_TOKEN` | 30-character alphanumeric API token (no quotes) | Pushover dashboard → **Create an Application / API Token** |

> **Note:** Both `server.py` and `actions.py` call `load_dotenv(override=True)`, so values in `.env` will override any matching environment variables already set in your shell.

### 3. Add your personal context files

1. **`profile.pdf`** — Go to your LinkedIn profile, click **More → Save to PDF**, rename the downloaded file to `profile.pdf`, and place it in the project root directory.
2. **`bio.txt`** — Edit `bio.txt` with a brief introduction (e.g., your name, title, and a sentence or two about what you do).

## Running the App

Make sure you run the app from the **project root directory** so `persona.py` can locate `profile.pdf` and `bio.txt`.

With `uv`:

```bash
uv run python server.py
```

Or with an activated virtual environment:

```bash
python server.py
```

Gradio will print the local URL in the terminal (by default `http://127.0.0.1:7860`).

## Customization

- **Model** — Update `MODEL_NAME` in `server.py` (currently `"openai/gpt-6.1-terra"`) to any model supported by OpenRouter.
- **Persona & Rules** — Adjust `SYSTEM_INSTRUCTIONS` in `persona.py`.
- **Theme & Prompts** — Modify `PROMPT_STARTERS`, the CSS custom properties in `THEME_CSS`, or `THEME_JS` in `theme.py`. Gradio automatically toggles `.dark` on `<body>`, and the stylesheet switches between dark and light palettes accordingly:
  - **Dark mode**: `#0b0f14` background, `#2dd4bf` teal accent, `#4f46e5` indigo user bubbles, `#f97066` coral assistant stripe.
  - **Light mode**: `#f3f6f8` background, `#0f766e` teal accent, `#4338ca` indigo user bubbles, `#e05348` coral assistant stripe.
- **Notifications** — Extend or replace `send_alert()` in `actions.py` if you want to route alerts to email, Slack, or a database instead of Pushover.

## Operational Notes

- `persona.py` reads `profile.pdf` and `bio.txt` immediately at import time using relative paths; if either file is missing or you launch from another working directory, startup will fail.
- `actions.py` sends Pushover notifications without checking HTTP response codes or validating that `PUSHOVER_USER` and `PUSHOVER_TOKEN` are set. Verify both values in `.env` so lead capture and unknown-question logging work reliably.

## License

This project is licensed under the [Apache License 2.0](LICENSE).
