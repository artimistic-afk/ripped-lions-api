from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from expenses.models import Expense
from expenses.serializers import ExpenseCreate, ExpenseUpdate


def list_expenses(db: Session, month: str | None = None) -> list[Expense]:
    """All expenses, or only one month's if a month is given."""
    query = select(Expense).order_by(Expense.month, Expense.id)
    if month is not None:
        query = query.where(Expense.month == month)
    return list(db.scalars(query))


def get_expense(db: Session, expense_id: int) -> Expense | None:
    """One expense by its number, or None if there isn't one."""
    return db.get(Expense, expense_id)


def create_expense(db: Session, data: ExpenseCreate) -> Expense:
    """Save a new expense, stamped with today's date."""
    expense = Expense(**data.model_dump(), entered_on=date.today())
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


def update_expense(db: Session, expense: Expense, data: ExpenseUpdate) -> Expense:
    """Change only the fields the client sent."""
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(expense, field, value)
    db.commit()
    db.refresh(expense)
    return expense


def delete_expense(db: Session, expense: Expense) -> None:
    """Remove a wrong expense completely."""
    db.delete(expense)
    db.commit()