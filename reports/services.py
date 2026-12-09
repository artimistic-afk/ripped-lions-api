from datetime import date, timedelta

from sqlalchemy.orm import Session

from config.settings import settings
from expenses.services import list_expenses
from members.services import list_members
from payments.models import Payment
from payments.services import list_payments, membership_status
from supplements.services import list_sales


def month_income(db: Session, month: str) -> dict:
    """All money in for one month: membership fees, registration fees, supplements."""
    payments = list_payments(db, month=month)
    paid = [p for p in payments if p.status == "Paid"]
    fees = sum(p.fee for p in paid)
    cash = sum(p.fee for p in paid if p.mode == "Cash")
    registrations = sum(1 for p in paid if p.reg_fee_paid)
    reg_fees = registrations * settings.reg_fee
    supplements = sum(sale["total"] for sale in list_sales(db, month))
    return {
        "month": month,
        "receipts": len(payments),
        "paid": len(paid),
        "unpaid_or_pending": len(payments) - len(paid),
        "membership_fees": fees,
        "cash": cash,
        "online": fees - cash,
        "registrations": registrations,
        "registration_fees": reg_fees,
        "supplements": supplements,
        "total_income": fees + reg_fees + supplements,
    }


def profit_loss(db: Session, month: str) -> dict:
    """Income minus expenses for one month, with expenses by category."""
    income = month_income(db, month)
    by_category: dict[str, int] = {}
    for expense in list_expenses(db, month):
        by_category[expense.category] = (
            by_category.get(expense.category, 0) + expense.amount
        )
    total_expenses = sum(by_category.values())
    profit = income["total_income"] - total_expenses
    return {
        "month": month,
        "total_income": income["total_income"],
        "expenses": by_category,
        "total_expenses": total_expenses,
        "profit": profit,
        "result": "Profit" if profit >= 0 else "Loss",
    }


def latest_payments(db: Session) -> dict[str, Payment]:
    """Each member's most recent payment, keyed by member ID."""
    latest: dict[str, Payment] = {}
    for payment in list_payments(db):  # newest first
        latest.setdefault(payment.member_id, payment)
    return latest


def due_members(db: Session, days: int, today: date | None = None) -> dict:
    """Members whose membership ended in the last `days` days, not yet renewed."""
    today = today or date.today()
    oldest = today - timedelta(days=days)
    latest = latest_payments(db)
    due = []
    for member in list_members(db):
        payment = latest.get(member.id)
        if payment is not None and oldest <= payment.end_date < today:
            due.append(
                {
                    "member_id": member.id,
                    "name": member.name,
                    "ended": payment.end_date,
                    "days_overdue": (today - payment.end_date).days,
                    "last_fee": payment.fee,
                }
            )
    due.sort(key=lambda d: d["days_overdue"])
    return {
        "days": days,
        "count": len(due),
        "expected_if_all_renew": sum(d["last_fee"] for d in due),
        "members": due,
    }


def dashboard(db: Session, today: date | None = None) -> dict:
    """Today's snapshot of the gym."""
    today = today or date.today()
    month = today.isoformat()[:7]
    latest = latest_payments(db)
    statuses = [membership_status(latest.get(m.id), today) for m in list_members(db)]
    pnl = profit_loss(db, month)
    income = month_income(db, month)
    return {
        "date": today,
        "members_total": len(statuses),
        "active": statuses.count("Active"),
        "fees_pending": statuses.count("Fees Pending"),
        "not_active": statuses.count("Not Active"),
        "due_last_7_days": due_members(db, 7, today)["count"],
        "this_month": {
            "month": month,
            "income": income["total_income"],
            "cash": income["cash"],
            "online": income["online"],
            "expenses": pnl["total_expenses"],
            "profit": pnl["profit"],
        },
    }


def yearly(db: Session, year: int) -> dict:
    """Income, expenses and profit for every month of a year, plus totals."""
    months = []
    for number in range(1, 13):
        pnl = profit_loss(db, f"{year}-{number:02d}")
        months.append(
            {
                "month": pnl["month"],
                "income": pnl["total_income"],
                "expenses": pnl["total_expenses"],
                "profit": pnl["profit"],
            }
        )
    return {
        "year": year,
        "months": months,
        "total_income": sum(m["income"] for m in months),
        "total_expenses": sum(m["expenses"] for m in months),
        "total_profit": sum(m["profit"] for m in months),
    }