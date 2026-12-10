"""AI features: the AI reads the gym's real numbers and writes for the owner."""

import json

from groq import APIError, Groq

from config.settings import settings
from reports.services import due_members, month_income, profit_loss


class AIUnavailable(Exception):
    """The AI can't be reached: no API key, or Groq had a problem."""


INSIGHTS_PROMPT = """You are the business assistant of Ripped Lions Gym in Islamabad.
You get one month's figures as JSON. All money is in PKR.
Write 4 to 6 short bullet points for the gym owner:
how the month went, the change from the previous month, the biggest expense,
and how many members to follow up with.
Use ONLY the numbers given. Never invent a number."""


def ask_llm(system: str, user: str) -> str:
    """Send one question to the AI and return its answer as text."""
    if not settings.groq_api_key:
        raise AIUnavailable("GROQ_API_KEY is not set in .env")
    client = Groq(api_key=settings.groq_api_key)
    try:
        response = client.chat.completions.create(
            model=settings.groq_model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.3,
        )
    except APIError as error:
        raise AIUnavailable(f"Groq error: {error}") from error
    return response.choices[0].message.content


def previous_month(month: str) -> str:
    """'2026-01' -> '2025-12', '2026-11' -> '2026-10'."""
    year, mon = map(int, month.split("-"))
    return f"{year - 1}-12" if mon == 1 else f"{year}-{mon - 1:02d}"


def monthly_insights(db, month: str) -> dict:
    """Collect the month's numbers from the reports app, then the AI explains them."""    
    due = due_members(db, 7)
    before = month_income(db, previous_month(month))
    facts = {
        "month": month,
        "income": month_income(db, month),
        "profit_and_loss": profit_loss(db, month),
        "previous_month_income": before["total_income"],
        "members_overdue_right_now": due["count"],
        "expected_if_they_all_renew": due["expected_if_all_renew"],
    }
    text = ask_llm(INSIGHTS_PROMPT, json.dumps(facts))
    return {"month": month, "insights": text, "facts": facts}