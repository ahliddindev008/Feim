from typing import Any

import psycopg
from psycopg.rows import dict_row

from .config import DATABASE_URL, ENVIRONMENT

if not DATABASE_URL.startswith(("postgres://", "postgresql://")):
    raise RuntimeError("DATABASE_URL-и PostgreSQL бояд дар муҳит ё файли .env муайян шавад")


class PostgreSQLConnection:
    def __init__(self, connection: psycopg.Connection[Any]):
        self._connection = connection

    def __enter__(self):
        self._connection.__enter__()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return self._connection.__exit__(exc_type, exc_value, traceback)

    def close(self) -> None:
        self._connection.close()

    def execute(self, sql: str, parameters=()):
        return self._connection.execute(sql.replace("?", "%s"), parameters)


def connect_db() -> PostgreSQLConnection:
    options = {"sslmode": "require"} if ENVIRONMENT == "production" else {}
    return PostgreSQLConnection(
        psycopg.connect(DATABASE_URL, row_factory=dict_row, **options)
    )


def init_db() -> None:
    options = {"sslmode": "require"} if ENVIRONMENT == "production" else {}
    with psycopg.connect(DATABASE_URL, **options) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS schedule (
                id BIGSERIAL PRIMARY KEY,
                department_slug TEXT NOT NULL,
                specialty_slug TEXT NOT NULL,
                group_name TEXT NOT NULL,
                week_type TEXT NOT NULL CHECK (week_type IN ('odd', 'even')),
                day TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                subject TEXT NOT NULL,
                room TEXT NOT NULL,
                teacher TEXT NOT NULL
            )
            """
        )
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS schedule_specialties (
                specialty_slug TEXT PRIMARY KEY,
                department_slug TEXT NOT NULL,
                name TEXT NOT NULL,
                study_language TEXT NOT NULL,
                group_mode TEXT NOT NULL CHECK (group_mode IN ('single', 'ab'))
            )
            """
        )
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS exam_rating_schedules (
                id BIGSERIAL PRIMARY KEY,
                schedule_type TEXT NOT NULL CHECK (schedule_type IN ('exam', 'rating')),
                exam_date DATE NOT NULL,
                specialty TEXT NOT NULL,
                specialty_code TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                location TEXT NOT NULL,
                subject TEXT NOT NULL,
                examiner TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS teacher_accounts (
                id BIGSERIAL PRIMARY KEY,
                full_name TEXT NOT NULL,
                username TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                profile_image_data BYTEA NOT NULL,
                profile_image_type TEXT NOT NULL,
                is_active BOOLEAN NOT NULL DEFAULT TRUE,
                created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        db.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS teacher_accounts_username_lower_idx
            ON teacher_accounts (LOWER(username))
            """
        )
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS posts (
                id BIGSERIAL PRIMARY KEY,
                category TEXT NOT NULL CHECK (category IN ('news', 'announcements')),
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                image_data BYTEA,
                image_type TEXT,
                created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        db.execute("ALTER TABLE posts ADD COLUMN IF NOT EXISTS image_data BYTEA")
        db.execute("ALTER TABLE posts ADD COLUMN IF NOT EXISTS image_type TEXT")
        db.execute("ALTER TABLE posts ADD COLUMN IF NOT EXISTS summary TEXT NOT NULL DEFAULT ''")
        db.execute(
            """
            ALTER TABLE posts ADD COLUMN IF NOT EXISTS author_id BIGINT
            REFERENCES teacher_accounts(id) ON DELETE SET NULL
            """
        )
        db.execute("ALTER TABLE posts DROP COLUMN IF EXISTS image")
