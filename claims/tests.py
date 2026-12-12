from pathlib import Path

from django.db import connections, models
from django.test import TransactionTestCase, override_settings
from django.urls import reverse
from django.views.generic import ListView, TemplateView

from db.database import connect_db
from db.import_json import import_claims
from .models import InsuranceClaim
from .storage import get_claim, get_claims, save_claim


class ClaimWebsiteTests(TransactionTestCase):
    databases = {"default", "claims"}

    def setUp(self):
        self.database_path = Path(connections["claims"].settings_dict["NAME"])
        self.settings_override = override_settings(DATABASE_PATH=self.database_path)
        self.settings_override.enable()
        connection = connect_db()
        connection.execute("DELETE FROM payments")
        connection.execute("DELETE FROM claims")
        connection.commit()
        connection.close()

    def tearDown(self):
        self.settings_override.disable()

    def make_claim(self, claim_id="CLM-2026-TEST1234"):
        return InsuranceClaim(
            id=claim_id,
            claimant="Анна Смирнова",
            phone="+7 900 123-45-67",
            email="anna@example.ru",
            policy_type="auto",
            incident_date="2026-10-01",
            incident_address="Москва, Тверская, 1",
            description="Повреждено зеркало автомобиля.",
            status="new",
            created_at="2026-10-02T12:30+03:00",
        )

    def test_homepage_and_claim_list_load(self):
        save_claim(self.make_claim())

        homepage = self.client.get(reverse("home"))
        self.assertEqual(homepage.status_code, 200)
        self.assertTrue(
            issubclass(homepage.resolver_match.func.view_class, TemplateView)
        )
        self.assertEqual(homepage.context["counts"]["total"], 1)
        self.assertEqual(
            homepage.context["recent_claims"][0].id, "CLM-2026-TEST1234"
        )

        response = self.client.get(reverse("claim_list"))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            issubclass(response.resolver_match.func.view_class, ListView)
        )
        self.assertTrue(
            issubclass(response.resolver_match.func.view_class.model, models.Model)
        )
        self.assertContains(response, "CLM-2026-TEST1234")
        self.assertEqual(response.context["claims"][0].id, "CLM-2026-TEST1234")

    def test_claim_detail_and_status_filter_render(self):
        save_claim(self.make_claim())

        detail = self.client.get(
            reverse("claim_detail", args=["CLM-2026-TEST1234"])
        )
        filtered_list = self.client.get(
            reverse("claim_list"),
            {"status": "new"},
        )

        self.assertContains(detail, "Анна Смирнова")
        self.assertContains(detail, "Повреждено зеркало автомобиля.")
        self.assertContains(filtered_list, "CLM-2026-TEST1234")

    def test_claim_search_is_case_insensitive_for_russian_text(self):
        save_claim(self.make_claim())

        response = self.client.get(reverse("claim_list"), {"q": "АННА"})

        self.assertContains(response, "CLM-2026-TEST1234")

    def test_valid_form_creates_claim_in_sqlite(self):
        response = self.client.post(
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

        self.assertEqual(response.status_code, 302)
        self.assertEqual(get_claim(response.url.split("/")[-2]).claimant, "Иван Петров")

    def test_invalid_form_does_not_create_claim(self):
        response = self.client.post(
            reverse("claim_create"),
            {
                "claimant": "",
                "phone": "+7 999 111-22-33",
                "email": "not-an-email",
                "policy_type": "other",
                "incident_date": "not-a-date",
                "incident_address": "Москва",
                "description": "Описание",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(get_claims(), [])

    def test_claim_status_can_be_updated(self):
        claim = self.make_claim()
        save_claim(claim)

        response = self.client.post(
            reverse("claim_update_status", args=[claim.id]),
            {"status": "review"},
        )

        self.assertRedirects(response, reverse("claim_detail", args=[claim.id]))
        self.assertEqual(get_claim(claim.id).status, "review")

    def test_unknown_claim_returns_404(self):
        response = self.client.get(reverse("claim_detail", args=["missing"]))

        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "Страница не найдена", status_code=404)

    def test_json_import_is_repeatable(self):
        record = self.make_claim().to_dict()

        self.assertEqual(import_claims([record]), 1)
        self.assertEqual(import_claims([record]), 1)
        self.assertEqual(len(self.client.get(reverse("claim_list")).context["claims"]), 1)

    def test_policy_app_lists_database_records(self):
        save_claim(self.make_claim())

        response = self.client.get(reverse("policies:policy_list"))

        self.assertContains(response, "Автострахование")
        self.assertContains(response, "Страхование путешествий")

    def test_payment_app_shows_joined_payment_data(self):
        save_claim(self.make_claim())
        connection = connect_db()
        try:
            connection.execute(
                "INSERT INTO payments (claim_id, amount, paid_at, note) "
                "VALUES (?, ?, ?, ?)",
                ("CLM-2026-TEST1234", 15000, "2026-10-03", "Тестовая выплата"),
            )
            connection.commit()
        finally:
            connection.close()

        response = self.client.get(reverse("payments:payment_list"))

        self.assertContains(response, "Тестовая выплата")
        self.assertContains(response, "Анна Смирнова")
        self.assertContains(response, "15000")
