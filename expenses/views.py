from fastapi import HTTPException

from config.database import DbSession
from config.validators import MonthQuery
from expenses import services
from expenses.models import Expense
from expenses.serializers import ExpenseCreate, ExpenseOut, ExpenseUpdate


def find_or_404(db: DbSession, expense_id: int) -> Expense:
    """Get the expense, or stop the request with 404 if there isn't one."""
    expense = services.get_expense(db, expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


def list_expenses(db: DbSession, month: MonthQuery = None) -> list[ExpenseOut]:
    """GET /api/v1/expenses?month=2026-11: list expenses (optionally one month)."""
    return services.list_expenses(db, month)


def create_expense(data: ExpenseCreate, db: DbSession) -> ExpenseOut:
    """POST /api/v1/expenses: add an expense."""
    return services.create_expense(db, data)


def get_expense(expense_id: int, db: DbSession) -> ExpenseOut:
    """GET /api/v1/expenses/{expense_id}: one expense."""
    return find_or_404(db, expense_id)


def update_expense(expense_id: int, data: ExpenseUpdate, db: DbSession) -> ExpenseOut:
    """PUT /api/v1/expenses/{expense_id}: correct an expense."""
    expense = find_or_404(db, expense_id)
    return services.update_expense(db, expense, data)


def delete_expense(expense_id: int, db: DbSession) -> None:
    """DELETE /api/v1/expenses/{expense_id}: remove a wrong expense."""
    expense = find_or_404(db, expense_id)
    services.delete_expense(db, expense)