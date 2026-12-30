from __future__ import annotations

import hashlib
import sqlite3
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Opportunity:
    title: str
    url: str
    description: str = ""

    @property
    def fingerprint(self) -> str:
        raw = f"{self.title.strip().lower()}|{self.url.strip().lower()}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


class OpportunityStore:
    """SQLite store with fingerprint-based deduplication."""

    def __init__(self, database_path: str | Path = ":memory:") -> None:
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.database_path)
        self.connection.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self) -> None:
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS opportunities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fingerprint TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL,
                url TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self.connection.commit()

    def add(self, opportunity: Opportunity) -> bool:
        """Insert an opportunity. Return False when it already exists."""
        cursor = self.connection.execute(
            """
            INSERT OR IGNORE INTO opportunities
                (fingerprint, title, url, description)
            VALUES (?, ?, ?, ?)
            """,
            (
                opportunity.fingerprint,
                opportunity.title,
                opportunity.url,
                opportunity.description,
            ),
        )
        self.connection.commit()
        return cursor.rowcount == 1

    def list(self, limit: int = 50) -> list[dict[str, object]]:
        rows = self.connection.execute(
            """
            SELECT id, title, url, description, created_at
            FROM opportunities
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]

    def close(self) -> None:
        self.connection.close()
