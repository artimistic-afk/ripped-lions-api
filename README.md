# Ripped Lions API

Backend for a gym management system: members, membership packages, payments, expenses,
supplement sales and business reports, with an AI assistant that answers questions about the data.
Built with **FastAPI**, **PostgreSQL** and **SQLAlchemy**. The React admin panel is in the separate
**ripped-lions-web** repository.

## Features

- **Members**: add, search, edit and deactivate members (soft delete, history is kept)
- **Packages**: membership plans with a default fee and length; retired plans stay linked to old payments
- **Payments**: receipts with fee, mode (cash/online), status and registration fee; the end date is
  calculated from the package; membership status (active, fees pending, not active) is worked out
  from the latest payment; next receipt number suggestion
- **Expenses**: monthly costs by category (rent, electricity, salary, other)
- **Supplements**: products priced per scoop and sales records (the price is copied into each sale)
- **Reports**: dashboard, monthly income, profit and loss, yearly summary, members due for renewal,
  and a statistics endpoint (money, members by gender, packages, supplements, top members)
- **Login and roles**: JWT tokens, bcrypt-hashed passwords, owner and staff roles
  (401 without a valid token, 403 for staff on owner-only endpoints)
- **AI assistant** (Groq LLM):
  - monthly insights: the API calculates the figures and the AI only explains them;
    the figures are returned next to the text so every number can be checked
  - renewal reminder messages in English or Roman Urdu
  - "Ask your data": an agent with tool calling that picks read-only tools (reports, member search,
    payment history) and can write its own SQL, with chat history for follow-up questions
- **Excel import**: a script that loads historical data through the API's own validation
- **Tests**: 60 pytest tests on an in-memory database, with a fake AI model

## Safe text-to-SQL

The agent's SQL tool has four layers of protection:

1. It connects as a separate **read-only PostgreSQL user** (`ai_reader`)
2. That user has **no access to members' phone numbers**
3. Only **one `SELECT`** is accepted, run inside a **read-only transaction**
4. A **5-second timeout** and a **50-row limit**

## Tech stack

Python · FastAPI · Pydantic v2 · SQLAlchemy 2 · Alembic · PostgreSQL 17 · Docker Compose ·
PyJWT · bcrypt · Groq (OpenAI-compatible API) · pytest

## Project structure

Each app follows the same pattern: `models.py` (tables), `serializers.py` (request and response
shapes), `services.py` (logic), `views.py` (endpoints), `urls.py` (routes), `tests.py`.

```
config/        settings (.env), database sessions, routers, the FastAPI app (asgi.py)
members/       packages/      payments/      expenses/      supplements/
reports/       users/ (login, roles)         ai/ (LLM, tools, agent loop)
migrations/    Alembic database migrations
scripts/       create_owner.py, import_excel.py
```

A request goes: `urls` → `views` → `serializers` (validation) → `services` → database, and back.

## Getting started

Requirements: Python 3.11 or newer, Docker Desktop.

```bash
# 1. Settings: copy the example and fill in your own values
copy .env.example .env          # macOS/Linux: cp .env.example .env

# 2. Start PostgreSQL (and pgAdmin on http://localhost:5050)
docker compose up -d

# 3. Python environment
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# 4. Create the tables
alembic upgrade head

# 5. Create the first owner account
python scripts/create_owner.py

# 6. Run the API
uvicorn config.asgi:app --reload
```

Open http://127.0.0.1:8000/docs and log in with the **Authorize** button.

### Settings (`.env`)

| Setting | Purpose |
| --- | --- |
| `DATABASE_URL` | PostgreSQL connection for the app |
| `POSTGRES_*`, `PGADMIN_*` | Used by `docker compose` |
| `SECRET_KEY` | Signs login tokens; at least 32 random characters (required) |
| `REG_FEE` | Registration fee used in the reports |
| `GROQ_API_KEY`, `GROQ_MODEL` | The AI features; without a key they answer 503 |
| `AI_DATABASE_URL` | Connection for the read-only `ai_reader` user (the SQL tool) |

### Optional: the read-only user for the SQL tool

Create a PostgreSQL user that can only read the business tables, without the phone column and
without the users table, and give it a statement timeout. For example, in pgAdmin:

```sql
CREATE ROLE ai_reader LOGIN PASSWORD 'choose-a-password';
GRANT CONNECT ON DATABASE ripped_lions TO ai_reader;
GRANT USAGE ON SCHEMA public TO ai_reader;
GRANT SELECT (id, name, gender, joined_on, is_active) ON members TO ai_reader;
-- then GRANT SELECT on each of the other business tables (not users)
ALTER ROLE ai_reader SET statement_timeout = '5s';
```

Then set `AI_DATABASE_URL` in `.env`. Without it, the agent still works with its ready-made tools.

### Importing old Excel data (optional)

With the API running:

```bash
python scripts/import_excel.py path/to/workbook.xlsx
```

Every row goes through the API's validation; anything unclear is written to `import_report.txt`.
Running it again skips rows that were already imported. The data and the report are kept out of
Git (`.gitignore`).

## Tests

```bash
pytest
```

Tests use an in-memory SQLite database (through FastAPI's `dependency_overrides`) and a fake AI
model, so they need no PostgreSQL, no internet and no API key.