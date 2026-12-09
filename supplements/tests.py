CREATINE = {"name": "Creatine", "price_per_scoop": 250}
PRODUCTS = "/api/v1/supplements/products"
SALES = "/api/v1/supplements/sales"


def test_create_product_and_reject_duplicate(client):
    assert client.post(PRODUCTS, json=CREATINE).status_code == 201
    assert client.post(PRODUCTS, json=CREATINE).status_code == 409


def test_record_sale_works_out_total(client):
    client.post(PRODUCTS, json=CREATINE)
    response = client.post(SALES, json={"product_id": 1, "scoops": 3})
    assert response.status_code == 201
    assert response.json()["price_per_scoop"] == 250
    assert response.json()["total"] == 750


def test_old_sale_keeps_old_price(client):
    client.post(PRODUCTS, json=CREATINE)
    client.post(SALES, json={"product_id": 1, "scoops": 1})
    client.put(f"{PRODUCTS}/1", json={"price_per_scoop": 300})
    sales = client.get(SALES).json()
    assert sales[0]["price_per_scoop"] == 250


def test_sale_for_unknown_product_is_404(client):
    response = client.post(SALES, json={"product_id": 99, "scoops": 1})
    assert response.status_code == 404


def test_list_sales_by_month(client):
    client.post(PRODUCTS, json=CREATINE)
    sale = {"product_id": 1, "scoops": 1}
    client.post(SALES, json={**sale, "sale_date": "2026-11-20"})
    client.post(SALES, json={**sale, "sale_date": "2026-12-05"})
    december = client.get(SALES, params={"month": "2026-12"})
    assert len(december.json()) == 1

def test_list_sales_rejects_bad_month(client):
    response = client.get(SALES, params={"month": "Oct"})
    assert response.status_code == 422