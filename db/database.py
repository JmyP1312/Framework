import sqlite3
from pathlib import Path
from typing import Optional, Union

from django.conf import settings


PathLike = Union[str, Path]


def connect_db(database_path: Optional[PathLike] = None) -> sqlite3.Connection:
    path = Path(database_path or settings.DATABASE_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(path))
    connection.row_factory = sqlite3.Row
    connection.create_function("CASEFOLD", 1, str.casefold)
    connection.execute("PRAGMA foreign_keys = ON")
    schema_path = Path(__file__).with_name("schema.sql")
    connection.executescript(schema_path.read_text(encoding="utf-8"))
    return connection
