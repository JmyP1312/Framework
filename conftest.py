from pathlib import Path

import pytest
from django.db import connections

from claims.models import InsuranceClaim
from db.database import connect_db


@pytest.fixture
def claims_database(settings, django_db_setup, django_db_blocker):
    with django_db_blocker.unblock():
        database_path = Path(connections["claims"].settings_dict["NAME"])
        settings.DATABASE_PATH = database_path
        connection = connect_db(database_path)
        connection.execute("DELETE FROM payments")
        connection.execute("DELETE FROM claims")
        connection.commit()
        connection.close()
        yield database_path


@pytest.fixture
def sample_claim():
    return InsuranceClaim(
        id="CLM-2026-TEST1234",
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
