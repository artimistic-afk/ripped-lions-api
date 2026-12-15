"""AI features: the AI reads the gym's real numbers and writes for the owner."""

import json
from datetime import date

from groq import APIError, Groq

from ai.tools import TOOLS, run_tool
from config.settings import settings
from packages.services import get_package
from payments.services import list_payments, membership_status
from reports.services import due_members, month_income, profit_loss


class AIUnavailable(Exception):
    """The AI can't be reached: no API key, or Groq had a problem."""


INSIGHTS_PROMPT = """You are the business assistant of Ripped Lions Gym in Islamabad.
You get one month's figures as JSON. All money is in PKR.
Write 4 to 6 short bullet points for the gym owner:
how the month went, the change from the previous month, the biggest expense,
and how many members to follow up with.
Use ONLY the numbers given. Never invent a number."""


def chat(messages: list, tools: list | None = None):
    """Send a conversation to the AI and return its reply message."""
    if not settings.groq_api_key:
        raise AIUnavailable("GROQ_API_KEY is not set in .env")
    client = Groq(api_key=settings.groq_api_key)
    try:
        response = client.chat.completions.create(
            model=settings.groq_model,
            messages=messages,
            tools=tools,
            temperature=0.3,
        )
    except APIError as error:
        raise AIUnavailable(f"Groq error: {error}") from error
    return response.choices[0].message


def ask_llm(system: str, user: str) -> str:
    """Send one question to the AI and return its answer as text."""
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    return chat(messages).content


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


REMINDER_PROMPT = """You write WhatsApp messages for Ripped Lions Gym in Islamabad.
Write ONE short, friendly renewal reminder to the member described in the JSON.
Use their first name. Mention the date their membership ended (or ends) and the fee.
If the status is "Active", it is a gentle early reminder.
Write in the language asked for. At most 4 sentences. No hashtags.
Sign off as "Ripped Lions Gym". Use ONLY the facts given."""


def renewal_message(db, member, language: str = "English") -> dict:
    """Write a renewal reminder for one member, from their latest payment."""
    latest = list_payments(db, month=None, member_id=member.id)[0]
    today = date.today()
    facts = {
        "first_name": member.name.split()[0],
        "status": membership_status(latest, today),
        "membership_ends_on": latest.end_date.isoformat(),
        "days_overdue": max((today - latest.end_date).days, 0),
        "package": get_package(db, latest.package_id).name.replace(" (estimated)", ""),
        "fee_pkr": latest.fee,
        "language": language,
    }
    text = ask_llm(REMINDER_PROMPT, json.dumps(facts))
    return {"member_id": member.id, "message": text, "facts": facts}


ASK_PROMPT = """You are the data assistant of Ripped Lions Gym in Islamabad.
Today is {today}. Money is in PKR. Months look like 2026-11.
Answer the owner's question using the tools to get real data.
Prefer the ready-made tools. If none fits, write SQL with run_sql.
If a tool returns an error, read it, fix your call and try again.
Use ONLY numbers that came from a tool. Never guess or invent a number.
If the tools can't answer the question, say so.
Earlier messages of this chat come before the new question. Use them for
follow-up questions (like "and in November?" or "what did I just ask?").
Keep the answer short and clear."""

MAX_STEPS = 6 # stop the AI from calling tools forever
MAX_HISTORY = 10  # how many earlier chat messages the AI gets to see


def ask_data(db, question: str, history: list[dict] | None = None) -> dict:
    """The agent: the AI picks tools, we run them, until it can answer.

    history: earlier messages of the chat, oldest first, as
    {"role": "user" | "assistant", "content": "..."}. The AI itself remembers
    nothing between calls, so we send the recent chat again every time.
    """
    messages = [{"role": "system", "content": ASK_PROMPT.format(today=date.today())}]
    for turn in (history or [])[-MAX_HISTORY:]:
        messages.append({"role": turn["role"], "content": turn["content"]})
    messages.append({"role": "user", "content": question})
    steps = []
    for _ in range(MAX_STEPS):
        reply = chat(messages, tools=TOOLS)
        if not reply.tool_calls:  # no more tools needed: this is the answer
            return {"question": question, "answer": reply.content, "steps": steps}

        messages.append(
            {
                "role": "assistant",
                "content": reply.content or "",
                "tool_calls": [
                    {
                        "id": call.id,
                        "type": "function",
                        "function": {
                            "name": call.function.name,
                            "arguments": call.function.arguments,
                        },
                    }
                    for call in reply.tool_calls
                ],
            }
        )
        for call in reply.tool_calls:
            try:
                arguments = json.loads(call.function.arguments or "{}")
            except ValueError:
                arguments = {"error": "arguments were not valid JSON"}
            result = run_tool(db, call.function.name, arguments)
            steps.append({"tool": call.function.name, "arguments": arguments})
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(result, default=str),
                }
            )
    answer = "Sorry, I needed too many steps to answer that. Try a simpler question."
    return {"question": question, "answer": answer, "steps": steps}