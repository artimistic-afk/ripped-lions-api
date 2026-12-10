from datetime import date

from fastapi import HTTPException

from ai import services
from config.database import DbSession
from config.validators import MonthQuery


def insights(db: DbSession, month: MonthQuery = None):
    month = month or date.today().strftime("%Y-%m")
    try:
        return services.monthly_insights(db, month)
    except services.AIUnavailable as error:
        raise HTTPException(status_code=503, detail=str(error)) from error