import pytest
from django.urls import reverse

from claims.storage import save_claim
from db.database import connect_db


pytestmark = pytest.mark.django_db(databases=["default", "claims"])


def test_payment_list_opens_with_joined_data(
    client, claims_database, sample_claim
):
    save_claim(sample_claim)
    connection = connect_db(claims_database)
    connection.execute(
        "INSERT INTO payments (claim_id, amount, paid_at, note) "
        "VALUES (?, ?, ?, ?)",
        (sample_claim.id, 15000, "2026-10-03", "Тестовая выплата"),
    )
    connection.commit()
    connection.close()

    response = client.get(reverse("payments:payment_list"))

    assert response.status_code == 200
    assert "Тестовая выплата" in response.content.decode()
    assert "Анна Смирнова" in response.content.decode()
