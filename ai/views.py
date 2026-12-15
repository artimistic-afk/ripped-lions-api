from datetime import date
from typing import Literal

from fastapi import HTTPException

from ai import services
from ai.serializers import Question
from config.database import DbSession
from config.validators import MonthQuery
from members.services import get_member
from payments.services import list_payments


def insights(db: DbSession, month: MonthQuery = None):
    month = month or date.today().strftime("%Y-%m")
    try:
        return services.monthly_insights(db, month)
    except services.AIUnavailable as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


def reminder(
    member_id: str,
    db: DbSession,
    language: Literal["English", "Roman Urdu"] = "English",
):
    member = get_member(db, member_id)
    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")
    if not list_payments(db, month=None, member_id=member.id):
        raise HTTPException(status_code=400, detail="This member has no payments yet")
    try:
        return services.renewal_message(db, member, language)
    except services.AIUnavailable as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


def ask(body: Question, db: DbSession):
    try:
        history = [turn.model_dump() for turn in body.history]
        return services.ask_data(db, body.question, history)
    except services.AIUnavailable as error:
        raise HTTPException(status_code=503, detail=str(error)) from error