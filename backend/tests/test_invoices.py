def test_create_invoice_computes_totals(client, login_as):
    headers = login_as(role_name="Admin")

    resp = client.post(
        "/api/v1/customers/", json={"name": "Acme Corp", "email": "billing@acme.test"}, headers=headers
    )
    assert resp.status_code == 201
    customer_id = resp.json()["id"]

    resp = client.get("/api/v1/tax-rates/", headers=headers)
    gst18_id = next(t["id"] for t in resp.json() if t["name"] == "GST 18%")

    payload = {
        "customer_id": customer_id,
        "items": [
            {
                "description": "Consulting services",
                "quantity": 2,
                "unit_price": 1000,
                "discount_percent": 10,
                "tax_rate_id": gst18_id,
            }
        ],
    }
    resp = client.post("/api/v1/invoices/", json=payload, headers=headers)

    assert resp.status_code == 201
    invoice = resp.json()
    assert invoice["invoice_number"].startswith("INV-")
    assert invoice["status"] == "draft"
    assert invoice["subtotal"] == 1800.0
    assert invoice["tax_amount"] == 324.0
    assert invoice["total_amount"] == 2124.0
    assert invoice["outstanding_amount"] == 2124.0


def test_submit_and_approve_invoice(client, login_as):
    admin_headers = login_as(role_name="Admin")

    resp = client.post("/api/v1/customers/", json={"name": "Acme Corp"}, headers=admin_headers)
    customer_id = resp.json()["id"]

    payload = {
        "customer_id": customer_id,
        "items": [{"description": "Item", "quantity": 1, "unit_price": 100}],
    }
    resp = client.post("/api/v1/invoices/", json=payload, headers=admin_headers)
    invoice_id = resp.json()["id"]

    resp = client.post(f"/api/v1/invoices/{invoice_id}/submit", headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["status"] == "pending_approval"

    resp = client.post(
        f"/api/v1/invoices/{invoice_id}/review", json={"status": "approved"}, headers=admin_headers
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "approved"
    assert resp.json()["approved_by"] is not None


def test_cannot_approve_invoice_still_in_draft(client, login_as):
    admin_headers = login_as(role_name="Admin")

    resp = client.post("/api/v1/customers/", json={"name": "Acme Corp"}, headers=admin_headers)
    customer_id = resp.json()["id"]

    payload = {
        "customer_id": customer_id,
        "items": [{"description": "Item", "quantity": 1, "unit_price": 100}],
    }
    resp = client.post("/api/v1/invoices/", json=payload, headers=admin_headers)
    invoice_id = resp.json()["id"]

    resp = client.post(
        f"/api/v1/invoices/{invoice_id}/review", json={"status": "approved"}, headers=admin_headers
    )
    assert resp.status_code == 400


def test_employee_cannot_review_invoices(client, login_as):
    admin_headers = login_as(role_name="Admin")
    employee_headers = login_as(role_name="Employee", email="employee@test.local")

    resp = client.post("/api/v1/customers/", json={"name": "Acme Corp"}, headers=admin_headers)
    customer_id = resp.json()["id"]

    payload = {
        "customer_id": customer_id,
        "items": [{"description": "Item", "quantity": 1, "unit_price": 100}],
    }
    resp = client.post("/api/v1/invoices/", json=payload, headers=admin_headers)
    invoice_id = resp.json()["id"]
    client.post(f"/api/v1/invoices/{invoice_id}/submit", headers=admin_headers)

    resp = client.post(
        f"/api/v1/invoices/{invoice_id}/review", json={"status": "approved"}, headers=employee_headers
    )
    assert resp.status_code == 403


def test_only_draft_invoices_can_be_deleted(client, login_as):
    admin_headers = login_as(role_name="Admin")

    resp = client.post("/api/v1/customers/", json={"name": "Acme Corp"}, headers=admin_headers)
    customer_id = resp.json()["id"]

    payload = {
        "customer_id": customer_id,
        "items": [{"description": "Item", "quantity": 1, "unit_price": 100}],
    }
    resp = client.post("/api/v1/invoices/", json=payload, headers=admin_headers)
    invoice_id = resp.json()["id"]
    client.post(f"/api/v1/invoices/{invoice_id}/submit", headers=admin_headers)

    resp = client.delete(f"/api/v1/invoices/{invoice_id}", headers=admin_headers)
    assert resp.status_code == 400
