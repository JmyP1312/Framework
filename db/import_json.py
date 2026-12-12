import json
import os
from pathlib import Path
from typing import Any, Dict, List

import django
from django.conf import settings

from db.database import connect_db


def import_claims(records: List[Dict[str, Any]]) -> int:
    columns = (
        "id",
        "claimant",
        "phone",
        "email",
        "policy_type",
        "incident_date",
        "incident_address",
        "description",
        "status",
        "created_at",
    )
    rows = []
    for record in records:
        missing_fields = set(columns) - set(record)
        if missing_fields:
            missing = ", ".join(sorted(missing_fields))
            raise ValueError("В записи JSON отсутствуют поля: {}".format(missing))
        rows.append(tuple(record[column] for column in columns))

    placeholders = ", ".join("?" for _ in columns)
    assignments = ", ".join(
        "{} = excluded.{}".format(column, column) for column in columns[1:]
    )
    query = (
        "INSERT INTO claims ({}) VALUES ({}) "
        "ON CONFLICT(id) DO UPDATE SET {}".format(
            ", ".join(columns),
            placeholders,
            assignments,
        )
    )

    connection = connect_db()
    try:
        with connection:
            connection.executemany(query, rows)
    finally:
        connection.close()
    return len(rows)


def main() -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    django.setup()
    json_path = Path(settings.CLAIMS_DATA_FILE)
    records = json.loads(json_path.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise ValueError("Файл страховых заявок должен содержать список записей.")
    if any(not isinstance(record, dict) for record in records):
        raise ValueError("Каждая запись в файле заявок должна быть объектом JSON.")
    imported = import_claims(records)
    print("Импортировано заявок: {}".format(imported))


if __name__ == "__main__":
    main()
