from dataclasses import asdict, dataclass
from typing import Dict

from django.db import models


POLICY_TYPES = (
    ("auto", "Автострахование"),
    ("property", "Страхование имущества"),
    ("health", "Страхование здоровья"),
    ("travel", "Страхование путешествий"),
)

CLAIM_STATUSES = (
    ("new", "Новая"),
    ("review", "На рассмотрении"),
    ("need_info", "Ожидает документы"),
    ("approved", "Одобрена"),
    ("rejected", "Отклонена"),
    ("paid", "Выплачена"),
)


@dataclass
class InsuranceClaim:
    id: str
    claimant: str
    phone: str
    email: str
    policy_type: str
    incident_date: str
    incident_address: str
    description: str
    status: str
    created_at: str

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)

    @property
    def policy_label(self) -> str:
        return dict(POLICY_TYPES)[self.policy_type]

    @property
    def status_label(self) -> str:
        return dict(CLAIM_STATUSES)[self.status]


class InsuranceClaimRecord(models.Model):
    id = models.CharField(max_length=50, primary_key=True)
    claimant = models.CharField(max_length=200)
    phone = models.CharField(max_length=32)
    email = models.CharField(max_length=254)
    policy_type = models.CharField(max_length=20, choices=POLICY_TYPES)
    incident_date = models.CharField(max_length=32)
    incident_address = models.CharField(max_length=500)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=CLAIM_STATUSES)
    created_at = models.CharField(max_length=40)

    class Meta:
        managed = False
        db_table = "claims"

    @property
    def policy_label(self) -> str:
        return dict(POLICY_TYPES)[self.policy_type]

    @property
    def status_label(self) -> str:
        return dict(CLAIM_STATUSES)[self.status]
