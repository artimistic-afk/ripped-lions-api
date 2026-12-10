"""The tools the AI may use. All of them only READ data; none can change it."""

import re
from functools import lru_cache

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from config.settings import settings
from config.validators import MONTH_PATTERN
from members.services import get_member, list_members
from payments.services import list_payments, membership_status
from reports.services import dashboard, due_members, month_income, profit_loss, yearly


def check_month(month: str) -> str:
    if not re.match(MONTH_PATTERN, month):
        raise ValueError("month must look like 2026-11")
    return month


def find_members(db, name: str) -> list[dict]:
    found = [m for m in list_members(db) if name.lower() in m.name.lower()]
    return [
        {
            "id": m.id,
            "name": m.name,
            "joined_on": str(m.joined_on),
            "active": m.is_active,
        }
        for m in found[:10]
    ]


def member_payments(db, member_id: str) -> dict:
    member = get_member(db, member_id)
    if member is None:
        raise ValueError(f"no member with id {member_id}")
    payments = list_payments(db, month=None, member_id=member.id)
    return {
        "member": member.name,
        "status": membership_status(payments[0] if payments else None),
        "payments": [
            {"start": str(p.start_date), "end": str(p.end_date), "fee": p.fee}
            for p in payments
        ],
    }


def overdue_members(db, days: int) -> dict:
    due = due_members(db, days)
    due["members"] = [
        {key: value for key, value in m.items() if key != "phone"}
        for m in due["members"]
    ]
    return due


MAX_ROWS = 50


@lru_cache
def reader_engine():
    """A connection as the read-only database user ai_reader."""
    return create_engine(settings.ai_database_url, connect_args={"connect_timeout": 3})


def run_sql(query: str) -> dict:
    """Run ONE read-only SELECT written by the AI. Returns at most 50 rows."""
    if not settings.ai_database_url:
        raise ValueError("The SQL tool is not set up (AI_DATABASE_URL is empty)")
    query = query.strip().rstrip(";")
    if ";" in query or not query.lower().startswith(("select", "with")):
        raise ValueError("Only one SELECT query is allowed")
    with reader_engine().connect() as connection:
        connection.execute(text("SET TRANSACTION READ ONLY"))
        result = connection.execute(text(query))
        rows = [dict(row) for row in result.mappings().fetchmany(MAX_ROWS + 1)]
    return {
        "rows": rows[:MAX_ROWS],
        "more_rows_not_shown": len(rows) > MAX_ROWS,
    }


# Python name -> the function that runs it
RUNNERS = {
    "get_dashboard": lambda db, **a: dashboard(db),
    "get_month_income": lambda db, month: month_income(db, check_month(month)),
    "get_profit_loss": lambda db, month: profit_loss(db, check_month(month)),
    "get_yearly_report": lambda db, year: yearly(db, int(year)),
    "get_overdue_members": lambda db, days: overdue_members(db, int(days)),
    "find_members": lambda db, name: find_members(db, name),
    "get_member_payments": lambda db, member_id: member_payments(db, member_id),
    "run_sql": lambda db, query: run_sql(query),
}


def tool(name: str, description: str, params: dict | None = None) -> dict:
    """Describe one tool in the JSON format the AI understands.

    params: {"month": ("string", "Month like 2026-11")}
    """
    params = params or {}
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": {
                    key: {"type": kind, "description": text}
                    for key, (kind, text) in params.items()
                },
                "required": list(params),
            },
        },
    }


MONTH = {"month": ("string", "Month like 2026-11")}

# The AI needs to know the tables to write SQL
SCHEMA = """PostgreSQL tables (read-only):
members(id text like 'M-105', name, gender 'Male'/'Female', joined_on date,
  is_active bool)
packages(id, name, days, default_fee, is_active)
payments(id, receipt_no, member_id -> members.id, package_id -> packages.id,
  fee, start_date date, end_date date, reg_fee_paid bool,
  mode 'Cash'/'Online', status 'Paid'/'Unpaid'/'Pending')
expenses(id, month text like '2026-11', category 'Rent'/'Electricity'/'Salary'/'Other',
  amount, note, entered_on date)
"Supplement_Products"(id, name, price_per_scoop, is_active)
"Supplement_Sales"(id, product_id -> "Supplement_Products".id, sale_date date,
  scoops, price_per_scoop)
The two supplement table names need the double quotes.
One payment = one month (or package) of membership. Money is PKR.
Names like 'Hamza (2)' are a different person from 'Hamza'."""

# What the AI is told about each tool
TOOLS = [
    tool("get_dashboard", "Today's overview: member counts and this month's money."),
    tool("get_month_income", "One month's income: cash, online, total.", MONTH),
    tool("get_profit_loss", "One month's income, expenses and profit.", MONTH),
    tool(
        "get_yearly_report",
        "Income, expenses and profit for every month of one year.",
        {"year": ("integer", "Year like 2026")},
    ),
    tool(
        "get_overdue_members",
        "Members whose membership ended in the last N days and who have not renewed.",
        {"days": ("integer", "How many days back to look, e.g. 7 or 30")},
    ),
    tool(
        "find_members",
        "Search members by (part of) their name.",
        {"name": ("string", "Name to search")},
    ),
    tool(
        "get_member_payments",
        "One member's status and full payment history.",
        {"member_id": ("string", "Member ID like M-105")},
    ),
    tool(
        "run_sql",
        "Run ONE read-only PostgreSQL SELECT query when no other tool fits. "
        "At most 50 rows come back. " + SCHEMA,
        {"query": ("string", "One SELECT query")},
    ),
]


def run_tool(db, name: str, arguments: dict):
    """Run the tool the AI asked for. Mistakes go back to the AI as an error."""
    runner = RUNNERS.get(name)
    if runner is None:
        return {"error": f"unknown tool {name}"}
    try:
        return runner(db, **arguments)
    except (TypeError, ValueError, SQLAlchemyError) as error:
        return {"error": str(error).splitlines()[0]}