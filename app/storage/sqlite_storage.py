import asyncio
import sqlite3
from datetime import datetime, timezone
from typing import List, Optional

from app.config import HISTORY_LIMIT, STATS_LIMIT


class CinemaStorage:
    """SQLite storage for per-user history and statistics."""

    def __init__(self, path: str) -> None:
        self.path = path

    async def initialize(self) -> None:
        """Create database tables if they are missing."""
        await self._execute(
            """
            CREATE TABLE IF NOT EXISTS searches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                query TEXT NOT NULL,
                tmdb_id INTEGER,
                title TEXT,
                created_at TEXT NOT NULL
            )
            """
        )

    async def log_search(
        self,
        user_id: int,
        query: str,
        tmdb_id: Optional[int],
        title: Optional[str],
    ) -> None:
        """Store a single user search."""
        await self._execute(
            """
            INSERT INTO searches (user_id, query, tmdb_id, title, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, query, tmdb_id, title, datetime.now(timezone.utc).isoformat()),
        )

    async def get_history(self, user_id: int) -> List[sqlite3.Row]:
        """Return recent search history for a user."""
        return await self._fetchall(
            """
            SELECT query, title, created_at
            FROM searches
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, HISTORY_LIMIT),
        )

    async def get_stats(self, user_id: int) -> List[sqlite3.Row]:
        """Return search statistics for a user."""
        return await self._fetchall(
            """
            SELECT title, tmdb_id, COUNT(*) AS cnt
            FROM searches
            WHERE user_id = ? AND tmdb_id IS NOT NULL
            GROUP BY tmdb_id, title
            ORDER BY cnt DESC, title
            LIMIT ?
            """,
            (user_id, STATS_LIMIT),
        )

    async def _execute(self, query: str, params: tuple = ()) -> None:
        """Execute a write query asynchronously."""
        def run() -> None:
            with sqlite3.connect(self.path) as conn:
                conn.execute(query, params)
                conn.commit()

        await asyncio.to_thread(run)

    async def _fetchall(self, query: str, params: tuple = ()) -> List[sqlite3.Row]:
        """Execute a read query asynchronously and return rows."""
        def run() -> List[sqlite3.Row]:
            with sqlite3.connect(self.path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute(query, params)
                return cursor.fetchall()

        return await asyncio.to_thread(run)