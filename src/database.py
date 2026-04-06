import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Generator

from .config import settings
from .models import Paper, Topic


def _get_db_path() -> str:
    return settings.database_url.replace("sqlite:///", "")


@contextmanager
def get_connection() -> Generator[sqlite3.Connection, None, None]:
    conn = sqlite3.connect(_get_db_path())
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS papers (
                arxiv_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                authors TEXT NOT NULL,
                abstract TEXT NOT NULL,
                categories TEXT NOT NULL,
                published TEXT NOT NULL,
                url TEXT NOT NULL,
                summary TEXT,
                summarized_at TEXT,
                created_at TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS topics (
                name TEXT PRIMARY KEY,
                query TEXT NOT NULL,
                enabled INTEGER DEFAULT 1
            );

            CREATE INDEX IF NOT EXISTS idx_papers_published
                ON papers(published DESC);
        """)


def upsert_paper(paper: Paper) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO papers (arxiv_id, title, authors, abstract, categories, published, url, summary, summarized_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(arxiv_id) DO UPDATE SET
                summary = COALESCE(excluded.summary, papers.summary),
                summarized_at = COALESCE(excluded.summarized_at, papers.summarized_at)
            """,
            (
                paper.arxiv_id,
                paper.title,
                json.dumps(paper.authors),
                paper.abstract,
                json.dumps(paper.categories),
                paper.published.isoformat(),
                paper.url,
                paper.summary,
                paper.summarized_at.isoformat() if paper.summarized_at else None,
            ),
        )
        conn.commit()


def get_papers(limit: int = 50, offset: int = 0) -> list[Paper]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM papers ORDER BY published DESC LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
    return [_row_to_paper(row) for row in rows]


def get_unsummarized_papers() -> list[Paper]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM papers WHERE summary IS NULL ORDER BY published DESC"
        ).fetchall()
    return [_row_to_paper(row) for row in rows]


def save_topic(topic: Topic) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO topics (name, query, enabled) VALUES (?, ?, ?)",
            (topic.name, topic.query, int(topic.enabled)),
        )
        conn.commit()


def get_topics() -> list[Topic]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM topics WHERE enabled = 1").fetchall()
    return [Topic(name=row["name"], query=row["query"], enabled=bool(row["enabled"])) for row in rows]


def _row_to_paper(row: sqlite3.Row) -> Paper:
    return Paper(
        arxiv_id=row["arxiv_id"],
        title=row["title"],
        authors=json.loads(row["authors"]),
        abstract=row["abstract"],
        categories=json.loads(row["categories"]),
        published=datetime.fromisoformat(row["published"]),
        url=row["url"],
        summary=row["summary"],
        summarized_at=datetime.fromisoformat(row["summarized_at"]) if row["summarized_at"] else None,
    )
