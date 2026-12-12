import pytest

from claims.forms import ClaimCreateForm, ClaimStatusForm


def test_claim_create_form_accepts_valid_data():
    form = ClaimCreateForm(
        data={
            "claimant": "Иван Петров",
            "phone": "+7 999 111-22-33",
            "email": "ivan@example.ru",
            "policy_type": "property",
            "incident_date": "2026-10-03",
            "incident_address": "Казань, Кремлёвская, 10",
            "description": "Повреждена входная дверь.",
        }
    )

    assert form.is_valid()
    assert form.cleaned_data["incident_date"].isoformat() == "2026-10-03"


@pytest.mark.parametrize(
    "status",
    ["new", "review", "need_info", "approved", "rejected", "paid"],
)
def test_claim_status_form_accepts_supported_status(status):
    form = ClaimStatusForm(data={"status": status})

    assert form.is_valid()


def test_claim_create_form_rejects_invalid_data():
    form = ClaimCreateForm(
        data={
            "claimant": "",
            "phone": "",
            "email": "not-an-email",
            "policy_type": "other",
            "incident_date": "not-a-date",
            "incident_address": "",
            "description": "",
        }
    )

    assert not form.is_valid()
