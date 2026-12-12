import pytest

from claims.storage import get_claim, get_claim_statistics, get_claims, save_claim, update_claim_status


pytestmark = pytest.mark.django_db(databases=["default", "claims"])


def test_save_and_get_claim(claims_database, sample_claim):
    save_claim(sample_claim)

    stored = get_claim(sample_claim.id)

    assert stored == sample_claim


def test_update_claim_status(claims_database, sample_claim):
    save_claim(sample_claim)

    updated = update_claim_status(sample_claim.id, "approved")

    assert updated.status == "approved"
    assert get_claim(sample_claim.id).status == "approved"


def test_claim_statistics(claims_database, sample_claim):
    save_claim(sample_claim)

    counts = get_claim_statistics()

    assert counts["total"] == 1
    assert counts["new"] == 1
    assert counts["paid"] == 0


def test_get_claims_returns_saved_claim(claims_database, sample_claim):
    save_claim(sample_claim)

    assert sample_claim in get_claims()
