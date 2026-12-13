from datetime import date
from typing import Annotated

from fastapi import Query

from config.database import DbSession
from config.validators import MonthQuery
from reports import services
from reports.stats import stats as build_stats


def this_month() -> str:
    """Today's month as text, e.g. '2026-12'."""
    return date.today().isoformat()[:7]


def dashboard(db: DbSession) -> dict:
    """GET /api/v1/reports/dashboard: today's snapshot."""
    return services.dashboard(db)


def monthly(db: DbSession, month: MonthQuery = None) -> dict:
    """GET /api/v1/reports/monthly?month=2026-11: income for one month."""
    return services.month_income(db, month or this_month())


def profit_loss(db: DbSession, month: MonthQuery = None) -> dict:
    """GET /api/v1/reports/profit-loss?month=2026-11: income, expenses, profit."""
    return services.profit_loss(db, month or this_month())


def yearly(db: DbSession, year: Annotated[int, Query(ge=2020, le=2100)]) -> dict:
    """GET /api/v1/reports/yearly?year=2026: every month of the year."""
    return services.yearly(db, year)


def due(db: DbSession, days: Annotated[int, Query(ge=1, le=365)] = 7) -> dict:
    """GET /api/v1/reports/due?days=7: who expired recently and hasn't renewed."""
    return services.due_members(db, days)


def stats(
    db: DbSession, year: Annotated[int | None, Query(ge=2020, le=2100)] = None
) -> dict:
    """GET /api/v1/reports/stats?year=2026: everything for the Stats page."""
    return build_stats(db, year or date.today().year)