def test_partial_payment_moves_invoice_to_partially_paid(client, approved_invoice):
    invoice, headers = approved_invoice
    assert invoice["total_amount"] == 2124.0

    resp = client.post(
        f"/api/v1/invoices/{invoice['id']}/payments",
        json={"amount": 1000, "payment_method": "bank_transfer", "reference_number": "TXN-001"},
        headers=headers,
    )
    assert resp.status_code == 201
    payment = resp.json()
    assert payment["amount"] == 1000.0

    resp = client.get(f"/api/v1/invoices/{invoice['id']}", headers=headers)
    updated = resp.json()
    assert updated["status"] == "partially_paid"
    assert updated["paid_amount"] == 1000.0
    assert updated["outstanding_amount"] == 1124.0


def test_full_payment_marks_invoice_paid(client, approved_invoice):
    invoice, headers = approved_invoice

    resp = client.post(
        f"/api/v1/invoices/{invoice['id']}/payments",
        json={"amount": 2124, "payment_method": "cash"},
        headers=headers,
    )
    assert resp.status_code == 201

    resp = client.get(f"/api/v1/invoices/{invoice['id']}", headers=headers)
    updated = resp.json()
    assert updated["status"] == "paid"
    assert updated["outstanding_amount"] == 0.0


def test_overpayment_is_rejected(client, approved_invoice):
    invoice, headers = approved_invoice

    resp = client.post(
        f"/api/v1/invoices/{invoice['id']}/payments",
        json={"amount": 5000, "payment_method": "cash"},
        headers=headers,
    )
    assert resp.status_code == 422


def test_payment_history_lists_recorded_payments(client, approved_invoice):
    invoice, headers = approved_invoice

    client.post(
        f"/api/v1/invoices/{invoice['id']}/payments",
        json={"amount": 500, "payment_method": "upi"},
        headers=headers,
    )
    client.post(
        f"/api/v1/invoices/{invoice['id']}/payments",
        json={"amount": 624, "payment_method": "upi"},
        headers=headers,
    )

    resp = client.get(f"/api/v1/invoices/{invoice['id']}/payments", headers=headers)
    assert resp.status_code == 200
    payments = resp.json()
    assert len(payments) == 2
    assert {p["amount"] for p in payments} == {500.0, 624.0}


def test_employee_cannot_record_payment(client, approved_invoice, login_as):
    invoice, _admin_headers = approved_invoice
    employee_headers = login_as(role_name="Employee", email="employee@test.local")

    resp = client.post(
        f"/api/v1/invoices/{invoice['id']}/payments",
        json={"amount": 100, "payment_method": "cash"},
        headers=employee_headers,
    )
    assert resp.status_code == 403
