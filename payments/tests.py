from datetime import date, timedelta

PAYMENTS = "/api/v1/payments"


def setup_member_and_package(client):
    """Ali (M-101) and the Standard Monthly package (id 1, 30 days, PKR 3,500)."""
    client.post("/api/v1/members", json={"name": "Ali", "gender": "Male"})
    client.post(
        "/api/v1/packages",
        json={"name": "Standard Monthly", "days": 30, "default_fee": 3500},
    )


def receipt(number, **changes):
    """A receipt for Ali on the Standard Monthly package, with optional changes."""
    return {"receipt_no": number, "member_id": "M-101", "package_id": 1, **changes}


def days_from_today(n):
    """A date n days from today, as text."""
    return (date.today() + timedelta(days=n)).isoformat()


def test_record_payment_uses_package_fee_and_days(client):
    setup_member_and_package(client)
    response = client.post(PAYMENTS, json=receipt(1001, start_date="2026-11-01"))
    assert response.status_code == 201
    assert response.json()["fee"] == 3500
    assert response.json()["end_date"] == "2026-12-01"


def test_duplicate_receipt_is_409(client):
    setup_member_and_package(client)
    client.post(PAYMENTS, json=receipt(1001))
    assert client.post(PAYMENTS, json=receipt(1001)).status_code == 409


def test_unknown_member_or_package_is_404(client):
    setup_member_and_package(client)
    assert client.post(PAYMENTS, json=receipt(1, member_id="M-999")).status_code == 404
    assert client.post(PAYMENTS, json=receipt(2, package_id=99)).status_code == 404


def test_bad_mode_is_422(client):
    setup_member_and_package(client)
    assert client.post(PAYMENTS, json=receipt(1001, mode="Card")).status_code == 422


def test_list_payments_by_month(client):
    setup_member_and_package(client)
    client.post(PAYMENTS, json=receipt(1001, start_date="2026-10-05"))
    client.post(PAYMENTS, json=receipt(1002, start_date="2026-11-05"))
    november = client.get(PAYMENTS, params={"month": "2026-11"}).json()
    assert [p["receipt_no"] for p in november] == [1002]


def test_status_active_then_fees_pending(client):
    setup_member_and_package(client)
    status_url = f"{PAYMENTS}/status/M-101"
    assert client.get(status_url).json()["status"] == "No payments yet"
    client.post(PAYMENTS, json=receipt(1001, start_date=days_from_today(-40)))
    assert client.get(status_url).json()["status"] == "Fees Pending"
    client.post(PAYMENTS, json=receipt(1002, start_date=days_from_today(-5)))
    assert client.get(status_url).json()["status"] == "Active"


def test_unpaid_receipt_means_not_active(client):
    setup_member_and_package(client)
    client.post(PAYMENTS, json=receipt(1001, status="Unpaid"))
    assert client.get(f"{PAYMENTS}/status/M-101").json()["status"] == "Not Active"


def test_payment_reactivates_member(client):
    setup_member_and_package(client)
    client.delete("/api/v1/members/M-101")
    client.post(PAYMENTS, json=receipt(1001))
    assert client.get("/api/v1/members/M-101").json()["is_active"] is True




def test_next_receipt_is_highest_plus_one(client):
    setup_member_and_package(client)
    assert client.get(f"{PAYMENTS}/next-receipt").json() == {"receipt_no": 1}
    client.post(PAYMENTS, json=receipt(1043))
    assert client.get(f"{PAYMENTS}/next-receipt").json() == {"receipt_no": 1044}