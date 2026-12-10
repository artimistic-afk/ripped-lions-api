"""Import the gym's old Excel data into the API, by calling the API itself.

Run it while the API is running (uvicorn config.asgi:app):

    python scripts/import_excel.py data/Ripped_Lions_LogsNew.xlsx

Every row goes through the API's own checks. Anything unclear is written to
import_report.txt. Safe to run more than once: rows already imported are skipped.
"""

import sys
from datetime import date, datetime

import httpx
import openpyxl

API = "http://127.0.0.1:8000/api/v1"
REPORT_FILE = "import_report.txt"
FIRST_DATA_ROW = 4  # rows 1-3 of "Payment Log" are titles and headers
RECEIPT_OFFSET = 100000  # old rows get receipt numbers 100000 + row number

# Column positions in "Payment Log" (0 = column A)
COL_NAME, COL_GENDER, COL_PACKAGE, COL_START = 1, 3, 4, 5
COL_FEE, COL_REG, COL_MODE, COL_STATUS, COL_NOTES = 8, 9, 10, 11, 13

LENGTHS = {"Monthly": 30, "Quarterly": 90, "Bi-Annual": 180}
PREMIUM_FROM = {"Monthly": 4500, "Quarterly": 12000, "Bi-Annual": 21500}

# "Monthly Revenue" sheet: (column, category, note); the sheet has no year
EXPENSE_YEAR = 2026
EXPENSE_COLUMNS = [
    (1, "Rent", ""),
    (2, "Electricity", ""),
    (3, "Salary", "Employee 1"),
    (4, "Salary", "Employee 2"),
    (5, "Salary", "Employee 3"),
    (6, "Other", ""),
]
MONTHS = [
    "January", "February", "March", "April", "May", "June", "July",
    "August", "September", "October", "November", "December",
]  # fmt: skip


def clean_name(name: str) -> str:
    """'  zeeshan   ali ' -> 'Zeeshan Ali' (the same rule as the API)."""
    return " ".join(name.split()).title()


def parse_date(value) -> tuple[date | None, str]:
    """An Excel cell as a date, plus a note if it had to be fixed."""
    if isinstance(value, datetime):
        return value.date(), ""
    if isinstance(value, str):
        try:
            day = datetime.strptime(value.strip(), "%m/%d/%Y").date()
        except ValueError:
            return None, f"unreadable date '{value}'"
        if day.year < 2020:  # the 0226 typo -> 2026
            fixed = day.replace(year=2000 + day.year % 100)
            return fixed, f"year typo '{value}' read as {fixed}"
        return day, ""
    return None, "no start date"


def estimated_package(length: str, fee: int) -> str:
    """The tier was never recorded, so estimate it from the fee paid."""
    tier = "Premium" if fee >= PREMIUM_FROM[length] else "Standard"
    return f"{tier} {length} (estimated)"


def setup_packages(api: httpx.Client) -> dict[str, int]:
    """Create the 6 '(estimated)' packages if missing. Returns name -> id."""
    existing = {p["name"]: p for p in api.get("/packages").json()}
    for length, days in LENGTHS.items():
        for tier in ("Standard", "Premium"):
            name = f"{tier} {length} (estimated)"
            if name not in existing:
                body = {"name": name, "days": days, "default_fee": 1000}
                existing[name] = api.post("/packages", json=body).json()
            elif not existing[name]["is_active"]:  # re-run: allow receipts again
                api.put(f"/packages/{existing[name]['id']}", json={"is_active": True})
    return {name: p["id"] for name, p in existing.items() if "(estimated)" in name}


def retire_packages(api: httpx.Client, packages: dict[str, int]) -> None:
    """Make the '(estimated)' packages inactive, so new receipts can't use them."""
    for package_id in packages.values():
        api.put(f"/packages/{package_id}", json={"is_active": False})


def import_payments(api: httpx.Client, sheet, report: dict) -> None:
    """Members and payments from the 'Payment Log' sheet."""
    packages = setup_packages(api)

    # What the API already has, so a re-run doesn't create duplicates
    name_to_ids: dict[str, list[str]] = {}
    months_paid: dict[str, set[str]] = {}
    for member in api.get("/members").json():
        base = member["name"].split(" (")[0].lower()
        name_to_ids.setdefault(base, []).append(member["id"])
        months_paid[member["id"]] = set()
    for payment in api.get("/payments").json():
        months_paid[payment["member_id"]].add(payment["start_date"][:7])

    seen = set()
    rows = sheet.iter_rows(min_row=FIRST_DATA_ROW, values_only=True)
    for row_no, row in enumerate(rows, start=FIRST_DATA_ROW):
        if not row[COL_NAME] or not str(row[COL_NAME]).strip():
            continue
        name = clean_name(str(row[COL_NAME]))
        where = f"Row {row_no} ({name})"

        start, note = parse_date(row[COL_START])
        if start is None:
            report["skipped"].append(f"{where}: {note}")
            continue
        if note:
            report["fixed"].append(f"{where}: {note}")

        fee = row[COL_FEE]
        if not isinstance(fee, (int, float)) or fee <= 0:
            report["skipped"].append(f"{where}: no fee entered")
            continue
        fee = int(fee)

        length = row[COL_PACKAGE] if row[COL_PACKAGE] in LENGTHS else "Monthly"
        if length != row[COL_PACKAGE]:
            report["fixed"].append(f"{where}: package '{row[COL_PACKAGE]}' -> Monthly")
        mode = row[COL_MODE] if row[COL_MODE] in ("Cash", "Online") else "Cash"
        status = (
            row[COL_STATUS]
            if row[COL_STATUS] in ("Paid", "Unpaid", "Pending")
            else "Paid"
        )
        gender = row[COL_GENDER] if row[COL_GENDER] in ("Male", "Female") else "Male"
        if row[COL_NOTES]:
            report["notes"].append(f"{where}: {str(row[COL_NOTES]).strip()}")

        if (name.lower(), start, fee) in seen:
            report["duplicates"].append(f"{where}: same name, date and fee as before")
            continue
        seen.add((name.lower(), start, fee))

        # Same name in a month they haven't paid for yet = the same person.
        # Same name twice in one month = two different people, e.g. "Hamza (2)".
        month = start.isoformat()[:7]
        ids = name_to_ids.get(name.lower(), [])
        member_id = next((i for i in ids if month not in months_paid[i]), None)
        if member_id is None:
            shown = f"{name} ({len(ids) + 1})" if ids else name
            if ids:
                report["split"].append(f"{where}: second '{name}' in {month}")
            body = {"name": shown, "gender": gender, "joined_on": start.isoformat()}
            member_id = api.post("/members", json=body).json()["id"]
            name_to_ids.setdefault(name.lower(), []).append(member_id)
            months_paid[member_id] = set()

        payment = {
            "receipt_no": RECEIPT_OFFSET + row_no,
            "member_id": member_id,
            "package_id": packages[estimated_package(length, fee)],
            "fee": fee,
            "start_date": start.isoformat(),
            "reg_fee_paid": row[COL_REG] == "Yes",
            "mode": mode,
            "status": status,
        }
        response = api.post("/payments", json=payment)
        if response.status_code == 409:
            report["already"].append(where)
        elif response.status_code != 201:
            report["skipped"].append(f"{where}: API said {response.text}")
            continue
        else:
            report["imported"].append(where)
        months_paid[member_id].add(month)

    retire_packages(api, packages)


def import_expenses(api: httpx.Client, sheet, report: dict) -> None:
    """Monthly costs from the 'Monthly Revenue' sheet."""
    rows = list(sheet.iter_rows(values_only=True))
    header = next(
        (i for i, r in enumerate(rows) if r[0] == "Month" and r[1] == "Rent"), None
    )
    if header is None:
        report["skipped"].append("Expenses: table not found")
        return
    for row in rows[header + 1 : header + 13]:
        if row[0] not in MONTHS:
            continue
        month = f"{EXPENSE_YEAR}-{MONTHS.index(row[0]) + 1:02d}"
        existing = api.get("/expenses", params={"month": month}).json()
        for column, category, who in EXPENSE_COLUMNS:
            amount = row[column]
            if not isinstance(amount, (int, float)) or amount <= 0:
                continue
            note = f"{who}, Excel" if who else "Excel"
            if any(e["category"] == category and e["note"] == note for e in existing):
                continue
            body = {
                "month": month,
                "category": category,
                "amount": int(amount),
                "note": note,
            }
            api.post("/expenses", json=body)
            report["expenses"].append(f"{month} {category} {int(amount):,}")


def write_report(report: dict) -> None:
    """Save everything worth checking to import_report.txt."""
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("RIPPED LIONS - EXCEL IMPORT REPORT\n")
        for section, lines in report.items():
            f.write(f"\n=== {section.upper()} ({len(lines)}) ===\n")
            for line in lines:
                f.write(f"  - {line}\n")


def main() -> None:
    excel_file = sys.argv[1] if len(sys.argv) > 1 else "data/Ripped_Lions_LogsNew.xlsx"
    print(f"Reading {excel_file} ...")
    workbook = openpyxl.load_workbook(excel_file, data_only=True)
    report = {
        "imported": [],
        "already": [],
        "skipped": [],
        "fixed": [],
        "duplicates": [],
        "split": [],
        "notes": [],
        "expenses": [],
    }
    with httpx.Client(base_url=API, timeout=30) as api:
        if api.get("/members").status_code != 200:
            sys.exit("The API isn't answering. Start it first: uvicorn config.asgi:app")
        import_payments(api, workbook["Payment Log"], report)
        import_expenses(api, workbook["Monthly Revenue"], report)
    write_report(report)
    for section, lines in report.items():
        print(f"  {section:<11} {len(lines)}")
    print(f"Details: {REPORT_FILE}")


if __name__ == "__main__":
    main()