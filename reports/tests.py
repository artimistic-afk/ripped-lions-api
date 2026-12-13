from datetime import date, timedelta

REPORTS = "/api/v1/reports"


def days_from_today(n):
    """A date n days from today, as text."""
    return (date.today() + timedelta(days=n)).isoformat()


def setup_gym(client):
    """2 members, 1 package (30 days, PKR 3,500) and a product (PKR 250)."""
    client.post("/api/v1/members", json={"name": "Ali", "gender": "Male"})
    client.post("/api/v1/members", json={"name": "Sara", "gender": "Female"})
    client.post(
        "/api/v1/packages",
        json={"name": "Standard Monthly", "days": 30, "default_fee": 3500},
    )
    client.post(
        "/api/v1/supplements/products",
        json={"name": "Creatine", "price_per_scoop": 250},
    )


def pay(client, number, member, start, **changes):
    """Record a receipt for the Standard Monthly package."""
    body = {"receipt_no": number, "member_id": member, "package_id": 1}
    client.post("/api/v1/payments", json={**body, "start_date": start, **changes})


def test_monthly_income_adds_fees_registrations_and_supplements(client):
    setup_gym(client)
    pay(client, 1, "M-101", "2026-11-02", reg_fee_paid=True)
    pay(client, 2, "M-102", "2026-11-10", mode="Online")
    pay(client, 3, "M-102", "2026-11-20", status="Unpaid")
    pay(client, 4, "M-101", "2026-10-02")
    sale = {"product_id": 1, "scoops": 2, "sale_date": "2026-11-15"}
    client.post("/api/v1/supplements/sales", json=sale)

    income = client.get(f"{REPORTS}/monthly", params={"month": "2026-11"}).json()
    assert income["membership_fees"] == 7000
    assert income["cash"] == 3500
    assert income["online"] == 3500
    assert income["registration_fees"] == 2000
    assert income["supplements"] == 500
    assert income["unpaid_or_pending"] == 1
    assert income["total_income"] == 9500


def test_profit_loss(client):
    setup_gym(client)
    pay(client, 1, "M-101", "2026-11-02")
    rent = {"month": "2026-11", "category": "Rent", "amount": 2000}
    client.post("/api/v1/expenses", json=rent)
    client.post(
        "/api/v1/expenses", json={**rent, "category": "Electricity", "amount": 500}
    )

    pnl = client.get(f"{REPORTS}/profit-loss", params={"month": "2026-11"}).json()
    assert pnl["expenses"] == {"Rent": 2000, "Electricity": 500}
    assert pnl["profit"] == 1000
    assert pnl["result"] == "Profit"


def test_due_members(client):
    setup_gym(client)
    pay(client, 1, "M-101", days_from_today(-33))  # ended 3 days ago
    pay(client, 2, "M-102", days_from_today(-50))  # ended 20 days ago
    due = client.get(f"{REPORTS}/due", params={"days": 7}).json()
    assert [m["name"] for m in due["members"]] == ["Ali"]
    assert due["expected_if_all_renew"] == 3500


def test_dashboard_counts_statuses(client):
    setup_gym(client)
    pay(client, 1, "M-101", days_from_today(-5))  # active
    pay(client, 2, "M-102", days_from_today(-40))  # fees pending
    board = client.get(f"{REPORTS}/dashboard").json()
    assert board["members_total"] == 2
    assert board["active"] == 1
    assert board["fees_pending"] == 1


def test_yearly_has_twelve_months(client):
    setup_gym(client)
    pay(client, 1, "M-101", "2026-03-01")
    year = client.get(f"{REPORTS}/yearly", params={"year": 2026}).json()
    assert len(year["months"]) == 12
    assert year["months"][2]["income"] == 3500
    assert year["total_income"] == 3500



def test_stats_counts_members_and_packages(client):
    package = client.post(
        "/api/v1/packages",
        json={"name": "Standard Monthly", "days": 30, "default_fee": 3000},
    ).json()
    people = [("Ali Khan", "Male"), ("Sana Tariq", "Female"), ("Bilal Ahmed", "Male")]
    for name, gender in people:
        member = client.post(
            "/api/v1/members", json={"name": name, "gender": gender}
        ).json()
    client.post(
        "/api/v1/payments",
        json={"receipt_no": 1, "member_id": member["id"], "package_id": package["id"]},
    )
    response = client.get(f"/api/v1/reports/stats?year={date.today().year}")
    assert response.status_code == 200
    data = response.json()
    assert data["members"]["gender_totals"] == {"Male": 2, "Female": 1}
    assert data["packages"][0]["receipts"] == 1
    assert data["top"]["most_regular"][0]["name"] == "Bilal Ahmed"




def test_stats_supplements_per_product(client):
    product = client.post(
        "/api/v1/supplements/products",
        json={"name": "Creatine", "price_per_scoop": 250},
    ).json()
    for scoops in (2, 3):
        client.post(
            "/api/v1/supplements/sales",
            json={"product_id": product["id"], "scoops": scoops},
        )
    response = client.get(f"/api/v1/reports/stats?year={date.today().year}")
    supplements = response.json()["supplements"]
    assert supplements["total_scoops"] == 5
    assert supplements["total_income"] == 1250
    assert supplements["products"][0]["sales"] == 2