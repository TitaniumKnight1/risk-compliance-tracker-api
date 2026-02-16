from __future__ import annotations

import os

import psycopg
from psycopg.conninfo import make_conninfo
from sqlalchemy.engine import make_url


def main() -> None:
    database_url = os.getenv("TEST_DATABASE_URL") or os.getenv("DATABASE_URL")
    if not database_url:
        raise SystemExit("TEST_DATABASE_URL or DATABASE_URL is required")

    url = make_url(database_url)
    db_name = url.database
    if not db_name:
        raise SystemExit("Database name missing in TEST_DATABASE_URL")

    admin_url = url.set(database="postgres")
    if not admin_url.host or not admin_url.username or not admin_url.password:
        raise SystemExit("Database host, user, and password are required")

    conninfo = make_conninfo(
        host=admin_url.host,
        port=admin_url.port or 5432,
        user=admin_url.username,
        password=admin_url.password,
        dbname=admin_url.database,
    )

    with psycopg.connect(conninfo, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
            exists = cur.fetchone() is not None
            if not exists:
                cur.execute(f'CREATE DATABASE "{db_name}"')
                print("Created test database:", db_name)
            else:
                print("Test database already exists:", db_name)


if __name__ == "__main__":
    main()
