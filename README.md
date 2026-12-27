# Customer Review Analyzer

Streamlit UI and FastAPI backend that analyze customer reviews with Google Gemini, then store results in SQLite.

## Requirements

- Python 3.12+ (project pins this in `.python-version`)
- [uv](https://docs.astral.sh/uv/getting-started/installation/) package manager

## 1. Install `uv`

Follow the official guide for your OS: [Install uv](https://docs.astral.sh/uv/getting-started/installation/).

On Windows (PowerShell), one common option:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Verify:

```bash
uv --version
```

## 2. Get or initialize the project

### Option A — Use this package (zip or GitHub)

Unzip the release or clone the repo, then open a terminal in the project folder (where `pyproject.toml` already exists).

```bash
cd path/to/customer-review
```

**Skip `uv init`** — the project is already initialized. Continue with [step 3](#3-create-a-virtual-environment-with-uv).

### Option B — Create a new project with `uv init`

If you are starting in an **empty folder** and want `uv` to scaffold the project:

```bash
mkdir customer-review
cd customer-review
uv init
```

`uv init` creates a starter layout, including:

- `pyproject.toml` — project metadata and dependency list
- `README.md` — project readme (you can replace it with this one)
- `.python-version` — default Python for the project (adjust if needed)

Pin Python 3.12 to match this app (if `uv init` picked another version):

```bash
uv python pin 3.12
```

Add the same dependencies this app uses (updates `pyproject.toml` and `uv.lock`):

```bash
uv add "fastapi[standard]>=0.136.3" "google-genai>=2.8.0" "pydantic>=2.13.4" "streamlit>=1.58.0" "requests>=2.34.2"
```

Copy in `app.py`, `api.py`, `database.py`, `.env.example`, and the rest of the source from this repository. Then continue with step 3.

## 3. Create a virtual environment with `uv`

`uv` stores the environment in `.venv` in the project directory.

**Option A — explicit venv (recommended first time):**

```bash
uv venv
```

This creates `.venv` using the Python version from `.python-version` (3.12). If that interpreter is missing:

```bash
uv python install 3.12
uv venv --python 3.12
```

**Option B — let `uv sync` create the venv for you** (see step 4).

## 4. Add and load (install) dependencies

Dependencies are declared in `pyproject.toml` and locked in `uv.lock`.

### Load / install everything from the lock file

From the project root:

```bash
uv sync
```

This will:

- Create `.venv` if it does not exist
- Install all packages from `uv.lock` into `.venv`
- Install the project in editable mode when applicable

After `uv sync`, dependencies are ready to use.

### Add a new dependency (optional)

`uv add` is the usual way to add packages after `uv init` or on an existing project. It updates `pyproject.toml` and `uv.lock`:

```bash
uv add requests
```

Example: the first-time setup for this app (if you used `uv init` in step 2B) uses `uv add` for FastAPI, Streamlit, Gemini, and related libraries.

To add a dev-only dependency:

```bash
uv add --dev pytest
```

Re-run `uv sync` on another machine (or after pulling changes) to match the lock file:

```bash
uv sync
```

### Use the virtual environment in your shell (optional)

You do **not** need to activate the venv if you always prefix commands with `uv run` (below). To activate manually:

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows (cmd):**

```cmd
.\.venv\Scripts\activate.bat
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

When activated, `python` and `pip` refer to the project venv.

## 5. Configure environment variables

Copy the example file and add your Google API key:

**Windows (PowerShell):**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux:**

```bash
cp .env.example .env
```

Edit `.env` and set `GOOGLE_API_KEY`. Optionally set `API_BASE_URL` (default: `http://127.0.0.1:8000`).

## 6. Run the FastAPI backend

Use a **first terminal**. From the project root:

**With `uv run` (no activation required):**

```bash
uv run uvicorn api:app --reload --host 127.0.0.1 --port 8000
```

**Or, with an activated venv:**

```bash
uvicorn api:app --reload --host 127.0.0.1 --port 8000
```

- API base URL: http://127.0.0.1:8000
- Interactive docs: http://127.0.0.1:8000/docs
- On startup, SQLite creates `feedback.db` in the project folder if needed.

Leave this terminal running.

## 7. Run the Streamlit application

Use a **second terminal**. From the same project root:

**With `uv run`:**

```bash
uv run streamlit run app.py
```

**Or, with an activated venv:**

```bash
streamlit run app.py
```

Streamlit prints a local URL (usually http://localhost:8501). The UI calls the FastAPI server at `API_BASE_URL` (default `http://127.0.0.1:8000`), so the API from step 6 must be running first.

## Quick reference

**New folder (full `uv` flow):**

```bash
uv init
uv python pin 3.12
uv venv
uv sync          # after dependencies are in pyproject.toml / lock file
```

**Existing zip/repo:**

```bash
cd customer-review
uv sync
```

**Run (two terminals):**

| Terminal | Command |
|----------|---------|
| 1 — API  | `uv run uvicorn api:app --reload --host 127.0.0.1 --port 8000` |
| 2 — UI   | `uv run streamlit run app.py` |

## API

| Method | Path        | Description             |
|--------|-------------|-------------------------|
| POST   | `/analyze`  | Analyze review text     |
| POST   | `/feedback` | Save analysis to SQLite |
| GET    | `/feedback` | List saved feedback     |

Sample reviews: `sample_customer_reviews.txt`.

## Notes

- `feedback.db` is created on first API start; it is not shipped in source packages.
- Do not commit `.env` or API keys.
- To rebuild the GitHub zip locally: `python scripts/make_github_zip.py`.