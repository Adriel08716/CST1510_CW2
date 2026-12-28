# CST1510 Coursework 2

A Streamlit application for exploring, managing, and cleaning earthquake/record data, backed by SQLite and user authentication.

## Repository Structure

- `main.py` — Application entry point
- `app_model/` — Database setup, authentication, user migration, and record CRUD helpers (`db.py`, `records.py`, `schema.py`, `session.py`, `users.py`)
- `pages/` — Multi-page Streamlit views
- `DATA/` — Project datasets and CSV files
- `tests/` — Standalone test suite (`tests.py`)
- `fetch_data.py` — Data fetching and tidying helpers (`tidy_data`)
- `load_data.py` — Data loading utilities
- `auth.py` — Legacy/text-based auth helpers

## Setup

1. Create and activate the virtual environment:
   ```cmd
   python -m venv .venv
   .venv\Scripts\activate
   ```
2. Install dependencies:
   ```cmd
   pip install -r requirements.txt
   ```

## Running the App

From the repository root with `.venv` active:

```cmd
streamlit run main.py
```

## Running Tests

The test suite uses a simple `check()` helper with `if/else` assertions, in-memory SQLite (`:memory:`), and `pathlib.Path` scratch files with cleanup—no `pytest` required:

```cmd
python -m tests.tests
```

## Notes on Tooling / AI Assistance

- Developed and tested in VS Code using Python with `.venv`.
- AI assistance was used for refactoring test cases; all code was reviewed and verified locally.