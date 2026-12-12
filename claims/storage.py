import sqlite3
from typing import List, Optional

from db.database import connect_db

from .models import InsuranceClaim


_CLAIM_FIELDS = (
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


def _to_claim(row: sqlite3.Row) -> InsuranceClaim:
    return InsuranceClaim(**dict(row))


def get_claims(
    status_filter: Optional[str] = None,
    search: Optional[str] = None,
) -> List[InsuranceClaim]:
    connection = connect_db()
    try:
        clauses = []
        parameters = []
        if status_filter:
            clauses.append("c.status = ?")
            parameters.append(status_filter)
        if search:
            clauses.append(
                "(CASEFOLD(c.id) LIKE CASEFOLD(?) "
                "OR CASEFOLD(c.claimant) LIKE CASEFOLD(?) "
                "OR CASEFOLD(p.name) LIKE CASEFOLD(?) "
                "OR CASEFOLD(c.incident_address) LIKE CASEFOLD(?))"
            )
            search_term = "%{}%".format(search)
            parameters.extend([search_term] * 4)
        where_clause = " WHERE " + " AND ".join(clauses) if clauses else ""
        rows = connection.execute(
            "SELECT {} FROM claims AS c "
            "JOIN policies AS p ON p.code = c.policy_type{} "
            "ORDER BY c.created_at DESC".format(
                ", ".join("c.{}".format(field) for field in _CLAIM_FIELDS),
                where_clause,
            ),
            parameters,
        ).fetchall()
        return [_to_claim(row) for row in rows]
    finally:
        connection.close()


def get_claim(claim_id: str) -> Optional[InsuranceClaim]:
    connection = connect_db()
    try:
        row = connection.execute(
            "SELECT {} FROM claims WHERE id = ?".format(", ".join(_CLAIM_FIELDS)),
            (claim_id,),
        ).fetchone()
        return _to_claim(row) if row is not None else None
    finally:
        connection.close()


def get_claim_statistics() -> dict:
    connection = connect_db()
    try:
        rows = connection.execute(
            "SELECT status, COUNT(*) AS total FROM claims GROUP BY status"
        ).fetchall()
        counts = {row["status"]: row["total"] for row in rows}
        return {
            "total": sum(counts.values()),
            "new": counts.get("new", 0),
            "review": counts.get("review", 0),
            "paid": counts.get("paid", 0),
        }
    finally:
        connection.close()


def save_claim(claim: InsuranceClaim) -> None:
    placeholders = ", ".join("?" for _ in _CLAIM_FIELDS)
    assignments = ", ".join(
        "{} = excluded.{}".format(field, field) for field in _CLAIM_FIELDS[1:]
    )
    query = (
        "INSERT INTO claims ({}) VALUES ({}) "
        "ON CONFLICT(id) DO UPDATE SET {}".format(
            ", ".join(_CLAIM_FIELDS),
            placeholders,
            assignments,
        )
    )
    connection = connect_db()
    try:
        with connection:
            connection.execute(
                query,
                tuple(getattr(claim, field) for field in _CLAIM_FIELDS),
            )
    finally:
        connection.close()


def update_claim_status(claim_id: str, status: str) -> Optional[InsuranceClaim]:
    connection = connect_db()
    try:
        with connection:
            cursor = connection.execute(
                "UPDATE claims SET status = ? WHERE id = ?",
                (status, claim_id),
            )
        if cursor.rowcount == 0:
            return None
    finally:
        connection.close()
    return get_claim(claim_id)
