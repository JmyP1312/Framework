import pytest

from claims.models import InsuranceClaim, InsuranceClaimRecord


pytestmark = pytest.mark.django_db(databases=["default", "claims"])


def test_insurance_claim_dataclass_has_labels(sample_claim):
    assert sample_claim.policy_label == "Автострахование"
    assert sample_claim.status_label == "Новая"


def test_insurance_claim_record_labels(claims_database):
    record = InsuranceClaimRecord(
        id="CLM-TEST",
        claimant="Тест",
        phone="+7",
        email="test@example.ru",
        policy_type="property",
        incident_date="2026-10-01",
        incident_address="Казань",
        description="Описание",
        status="review",
        created_at="2026-10-02",
    )

    assert record.policy_label == "Страхование имущества"
    assert record.status_label == "На рассмотрении"
