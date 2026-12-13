"""Numbers for the Stats page: money, members, packages and top lists."""

from collections import Counter, defaultdict
from datetime import date, timedelta

from sqlalchemy import func, select

from members.models import Member
from packages.models import Package
from payments.models import Payment
from reports.services import dashboard, month_income, profit_loss
from supplements.models import SupplementProduct, SupplementSale


def month_list(year: int) -> list[str]:
    return [f"{year}-{m:02d}" for m in range(1, 13)]


def money(db, year: int) -> dict:
    """Income, expenses and profit per month, cash vs online, expenses by category."""
    months, categories = [], Counter()
    cash = online = 0
    for month in month_list(year):
        income = month_income(db, month)
        pl = profit_loss(db, month)
        months.append(
            {
                "month": month,
                "income": income["total_income"],
                "expenses": pl["total_expenses"],
                "profit": pl["profit"],
            }
        )
        cash += income["cash"]
        online += income["online"]
        categories.update(pl["expenses"])
    return {
        "months": months,
        "total_income": sum(m["income"] for m in months),
        "total_expenses": sum(m["expenses"] for m in months),
        "total_profit": sum(m["profit"] for m in months),
        "cash": cash,
        "online": online,
        "expenses_by_category": dict(categories.most_common()),
    }


def members(db, year: int) -> dict:
    """Gender totals, membership status, and new / paying members per month."""
    start, end = date(year, 1, 1), date(year, 12, 31)

    gender_totals = dict(
        db.execute(select(Member.gender, func.count()).group_by(Member.gender)).all()
    )

    new = defaultdict(Counter)  # month -> {"Male": 3, "Female": 1}
    rows = db.execute(
        select(Member.joined_on, Member.gender).where(
            Member.joined_on.between(start, end)
        )
    )
    for joined_on, gender in rows:
        new[joined_on.isoformat()[:7]][gender] += 1

    paying = defaultdict(lambda: defaultdict(set))  # month -> gender -> member ids
    rows = db.execute(
        select(Payment.start_date, Member.gender, Payment.member_id)
        .join(Member, Member.id == Payment.member_id)
        .where(Payment.status == "Paid", Payment.start_date.between(start, end))
    )
    for start_date, gender, member_id in rows:
        paying[start_date.isoformat()[:7]][gender].add(member_id)

    dash = dashboard(db)
    return {
        "gender_totals": {g: gender_totals.get(g, 0) for g in ("Male", "Female")},
        "status": {
            "Active": dash["active"],
            "Fees Pending": dash["fees_pending"],
            "Not Active": dash["not_active"],
        },
        "per_month": [
            {
                "month": month,
                "new_male": new[month]["Male"],
                "new_female": new[month]["Female"],
                "paying_male": len(paying[month]["Male"]),
                "paying_female": len(paying[month]["Female"]),
            }
            for month in month_list(year)
        ],
    }


def packages(db, year: int) -> list[dict]:
    """How many receipts and how much money each package brought in."""
    rows = db.execute(
        select(Package.name, func.count(Payment.id), func.sum(Payment.fee))
        .join(Package, Package.id == Payment.package_id)
        .where(
            Payment.status == "Paid",
            Payment.start_date.between(date(year, 1, 1), date(year, 12, 31)),
        )
        .group_by(Package.name)
    )
    totals = defaultdict(lambda: {"receipts": 0, "income": 0})
    for name, receipts, income in rows:
        clean = name.replace(" (estimated)", "")  # merge imported + real packages
        totals[clean]["receipts"] += receipts
        totals[clean]["income"] += income or 0
    result = [{"package": name, **values} for name, values in totals.items()]
    return sorted(result, key=lambda p: p["receipts"], reverse=True)

def supplements(db, year: int) -> dict:
    """Scoops sold and money made per supplement product in one year."""
    money = func.sum(SupplementSale.scoops * SupplementSale.price_per_scoop)
    rows = db.execute(
        select(
            SupplementProduct.name,
            func.count(SupplementSale.id),
            func.sum(SupplementSale.scoops),
            money,
        )
        .join(SupplementProduct, SupplementProduct.id == SupplementSale.product_id)
        .where(SupplementSale.sale_date.between(date(year, 1, 1), date(year, 12, 31)))
        .group_by(SupplementProduct.name)
        .order_by(money.desc())
    )
    products = [
        {"product": name, "sales": sales, "scoops": scoops, "income": income}
        for name, sales, scoops, income in rows
    ]
    return {
        "total_income": sum(p["income"] for p in products),
        "total_scoops": sum(p["scoops"] for p in products),
        "products": products,
    }

def top_lists(db, today: date | None = None) -> dict:
    """Most regular members, and members who stopped paying in the last 30 days."""
    today = today or date.today()

    regular = db.execute(
        select(Member.id, Member.name, func.count(Payment.id).label("payments"))
        .join(Payment, Payment.member_id == Member.id)
        .where(Payment.status == "Paid")
        .group_by(Member.id, Member.name)
        .order_by(func.count(Payment.id).desc(), Member.name)
        .limit(10)
    )

    last_end = func.max(Payment.end_date)
    lapsed = db.execute(
        select(Member.id, Member.name, last_end)
        .join(Payment, Payment.member_id == Member.id)
        .group_by(Member.id, Member.name)
        .having(last_end < today, last_end >= today - timedelta(days=30))
        .order_by(last_end)
        .limit(10)
    )

    return {
        "most_regular": [
            {"id": i, "name": n, "payments": count} for i, n, count in regular
        ],
        "recently_lapsed": [
            {
                "id": i,
                "name": n,
                "ended_on": str(end),
                "days_overdue": (today - end).days,
            }
            for i, n, end in lapsed
        ],
    }


def stats(db, year: int, today: date | None = None) -> dict:
    return {
        "year": year,
        "money": money(db, year),
        "members": members(db, year),
        "packages": packages(db, year),
        "supplements": supplements(db, year),
        "top": top_lists(db, today),
    }