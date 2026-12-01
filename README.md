# Task-Management-REST-API-using-FastAPI.

A clean, SQLite-backed Task Management REST API built with FastAPI, Pydantic, and pytest. Designed with full CRUD coverage, explicit HTTP status and validation handling, partial vs. full update semantics (PATCH vs. PUT), and isolated temporary database testing (tmp_path + monkeypatch).

Key Capabilities & Engineering Highlights
Full CRUD Persistence: Supports creating, listing, retrieving, replacing (PUT), partially updating (PATCH), and deleting tasks backed by SQLite (database.py and tasks.db).

Distinct PATCH vs. PUT Semantics:

PATCH /tasks/{task_id} uses model_dump(exclude_unset=True) to apply only explicitly supplied fields—preserving omitted fields, distinguishing None from "" and False, handling idempotent same-value updates, and checking resource existence (404) before applying updates.

PUT /tasks/{task_id} handles full resource replacement and schema defaults for omitted fields.

Explicit Validation & Error Handling: Returns clear 404 responses for missing resources and 422 validation errors with field-level loc diagnostics for invalid types or constraints.

Isolated Test Suite: Uses pytest, TestClient, tmp_path, and monkeypatch to override database.DATABASE_PATH per test so every test runs against a fresh SQLite database without polluting tasks.db.

Project Structure
Plaintext
.
├── main.py          # FastAPI app, Pydantic models, CRUD endpoints, and error handling
├── database.py      # SQLite connection and persistence logic (DATABASE_PATH)
├── tasks.db         # Local SQLite database file
├── test_main.py     # pytest integration and validation test suite
└── README.md        # Project documentation

# Setup & Running Tests

1. Create and Activate a Virtual Environment
Bash
python3 -m venv .venv
source .venv/bin/activate

2. Install Dependencies
Bash
pip install fastapi uvicorn pytest httpx

3. Run the API Server
Bash
uvicorn main:app --reload
Interactive API docs are available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

4. Run the Test Suite
Bash
pytest -v

# Testing Approach

Each test in test_main.py isolates state using tmp_path and monkeypatch.setattr(database, "DATABASE_PATH", str(test_db)) inside a TestClient(app) context:

CRUD & Persistence: Verifies POST (201), GET (200), PUT (200), PATCH (200), and DELETE round-trips against SQLite.

Error & Validation Edge Cases: Verifies 404 on nonexistent task IDs and 422 on invalid types/payloads with targeted detail[*]["loc"] assertions.

Partial Update Edge Cases: Covers single-field updates (title, description, completed), multi-field updates, None vs. "" descriptions, True/False toggles, idempotent updates, and unknown payload fields.