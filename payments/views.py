from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from db.database import connect_db


def payment_list(request: HttpRequest) -> HttpResponse:
    connection = connect_db()
    try:
        payments = connection.execute(
            """
            SELECT p.id, p.amount, p.paid_at, p.note,
                   c.id AS claim_id, c.claimant
            FROM payments AS p
            JOIN claims AS c ON c.id = p.claim_id
            ORDER BY p.paid_at DESC
            """
        ).fetchall()
        totals = connection.execute(
            "SELECT COUNT(*) AS count, COALESCE(SUM(amount), 0) AS amount FROM payments"
        ).fetchone()
    finally:
        connection.close()
    return render(
        request,
        "payments/payment_list.html",
        {"payments": payments, "totals": totals},
    )
