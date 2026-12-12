import pytest
from django.urls import reverse

from claims.storage import save_claim


pytestmark = pytest.mark.django_db(databases=["default", "claims"])


def test_policy_list_opens(client, claims_database, sample_claim):
    save_claim(sample_claim)

    response = client.get(reverse("policies:policy_list"))

    assert response.status_code == 200
    assert "Автострахование" in response.content.decode()
