"""SQLite database connection, transaction management, and idempotent migrations."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

MIGRATIONS = Path(__file__).parent / "migrations"


class Database:
    """Thin wrapper over SQLite providing one-transaction-per-unit-of-work sessions."""

    def __init__(self, path: str):
        self.path = path
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(
            self.path,
            timeout=30.0,
            isolation_level=None,
            check_same_thread=False,
        )
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA busy_timeout = 5000")
        if self.path != ":memory:":
            conn.execute("PRAGMA journal_mode = WAL")
        return conn

    @contextmanager
    def session(self, write: bool = False) -> Iterator[sqlite3.Connection]:
        """Open a transaction: commit on success, roll back on any exception."""
        conn = self._connect()
        try:
            # IMMEDIATE acquires the write lock upfront so concurrent writers do not deadlock.
            conn.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield conn
            conn.execute("COMMIT")
        except BaseException:
            if conn.in_transaction:
                conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    def migrate(self) -> list[str]:
        """Apply any unapplied SQL migrations in order; safe to call repeatedly."""
        with self.session(write=True) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS schema_version (name TEXT PRIMARY KEY)")
            done = {row["name"] for row in conn.execute("SELECT name FROM schema_version")}
        applied: list[str] = []
        for sql_file in sorted(MIGRATIONS.glob("*.sql")):
            if sql_file.name in done:
                continue
            conn = self._connect()
            try:
                conn.executescript(
                    f"BEGIN IMMEDIATE;\n{sql_file.read_text(encoding='utf-8')}\nCOMMIT;"
                )
                with self.session(write=True) as conn_meta:
                    conn_meta.execute(
                        "INSERT INTO schema_version (name) VALUES (?)", (sql_file.name,)
                    )
                applied.append(sql_file.name)
            finally:
                conn.close()
        return applied
