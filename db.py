import json
from datetime import datetime

import aiosqlite

DB_PATH = "history.db"

TITLE_LENGTH = 100


async def init_db() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_title TEXT NOT NULL,
                match_score INTEGER NOT NULL,
                top_missing_skill TEXT,
                full_result TEXT NOT NULL,
                analyzed_at TEXT NOT NULL
            )
            """
        )
        await db.commit()


async def save_analysis(job_description: str, result: dict) -> int:
    job_title = job_description[:TITLE_LENGTH].strip()
    if len(job_description) > TITLE_LENGTH:
        job_title += "..."

    missing_skills = result.get("missing_skills") or []
    top_missing_skill = missing_skills[0] if missing_skills else None
    analyzed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            INSERT INTO analyses (job_title, match_score, top_missing_skill, full_result, analyzed_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (job_title, result["match_score"], top_missing_skill, json.dumps(result), analyzed_at),
        )
        await db.commit()
        return cursor.lastrowid


async def get_history() -> list[dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT id, job_title, match_score, top_missing_skill, analyzed_at
            FROM analyses
            ORDER BY id DESC
            """
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def get_analysis(analysis_id: int) -> dict | None:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT job_title, analyzed_at, full_result FROM analyses WHERE id = ?",
            (analysis_id,),
        ) as cursor:
            row = await cursor.fetchone()

    if row is None:
        return None

    result = json.loads(row["full_result"])
    result["job_title"] = row["job_title"]
    result["analyzed_at"] = row["analyzed_at"]
    return result
