from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from db.database import connect_db


def policy_list(request: HttpRequest) -> HttpResponse:
    connection = connect_db()
    try:
        policies = connection.execute(
            """
            SELECT p.code, p.name, p.description, COUNT(c.id) AS claim_count
            FROM policies AS p
            LEFT JOIN claims AS c ON c.policy_type = p.code
            GROUP BY p.code, p.name, p.description
            ORDER BY p.name
            """
        ).fetchall()
    finally:
        connection.close()
    return render(request, "policies/policy_list.html", {"policies": policies})
