import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.views.generic import CreateView, ListView, TemplateView

from claims.storage import get_claim, save_claim


pytestmark = pytest.mark.django_db(databases=["default", "claims"])


def test_user_registration_uses_createview_and_creates_user(client):
    response = client.get(reverse("user_register"))

    assert response.status_code == 200
    assert issubclass(response.resolver_match.func.view_class, CreateView)

    response = client.post(
        reverse("user_register"),
        {
            "username": "student",
            "password1": "StrongPassword123!",
            "password2": "StrongPassword123!",
        },
    )

    assert response.status_code == 302
    assert response.url == reverse("home")
    assert get_user_model().objects.filter(username="student").exists()


def test_user_registration_rejects_mismatched_passwords(client):
    response = client.post(
        reverse("user_register"),
        {
            "username": "student",
            "password1": "StrongPassword123!",
            "password2": "DifferentPassword123!",
        },
    )

    assert response.status_code == 200
    assert response.context["form"].errors
    assert not get_user_model().objects.filter(username="student").exists()


def test_homepage_opens_and_shows_recent_claim(client, claims_database, sample_claim):
    save_claim(sample_claim)

    response = client.get(reverse("home"))

    assert response.status_code == 200
    assert issubclass(response.resolver_match.func.view_class, TemplateView)
    assert response.context["counts"]["total"] == 1
    assert response.context["recent_claims"][0].id == sample_claim.id


def test_claim_list_opens_and_filters(client, claims_database, sample_claim):
    save_claim(sample_claim)

    response = client.get(reverse("claim_list"), {"status": "new"})

    assert response.status_code == 200
    assert issubclass(response.resolver_match.func.view_class, ListView)
    assert response.context["claims"][0].id == sample_claim.id


def test_claim_detail_opens(client, claims_database, sample_claim):
    save_claim(sample_claim)

    response = client.get(reverse("claim_detail", args=[sample_claim.id]))

    assert response.status_code == 200
    assert response.context["claim"].id == sample_claim.id


def test_unknown_claim_returns_404(client, claims_database):
    response = client.get(reverse("claim_detail", args=["missing"]))

    assert response.status_code == 404


def test_valid_form_creates_claim(client, claims_database):
    response = client.post(
        reverse("claim_create"),
        {
            "claimant": "Иван Петров",
            "phone": "+7 999 111-22-33",
            "email": "ivan@example.ru",
            "policy_type": "property",
            "incident_date": "2026-10-03",
            "incident_address": "Казань, Кремлёвская, 10",
            "description": "Повреждена входная дверь.",
        },
    )

    assert response.status_code == 302
    claim_id = response.url.rstrip("/").split("/")[-1]
    assert get_claim(claim_id).claimant == "Иван Петров"


def test_invalid_form_does_not_create_claim(client, claims_database):
    response = client.post(
        reverse("claim_create"),
        {
            "claimant": "",
            "phone": "",
            "email": "not-an-email",
            "policy_type": "other",
            "incident_date": "not-a-date",
            "incident_address": "",
            "description": "",
        },
    )

    assert response.status_code == 200
    assert response.context["form"].errors


def test_claim_status_can_be_updated(client, claims_database, sample_claim):
    save_claim(sample_claim)

    response = client.post(
        reverse("claim_update_status", args=[sample_claim.id]),
        {"status": "review"},
    )

    assert response.status_code == 302
    assert get_claim(sample_claim.id).status == "review"


def test_claim_status_update_rejects_get(client, claims_database, sample_claim):
    save_claim(sample_claim)

    response = client.get(
        reverse("claim_update_status", args=[sample_claim.id])
    )

    assert response.status_code == 404
