import json
from typing import Any, Optional, Tuple

import psycopg

DDL = """
CREATE TABLE IF NOT EXISTS requests (
  id BIGSERIAL PRIMARY KEY,
  requested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  endpoint TEXT NOT NULL,
  query_params JSONB NOT NULL,
  status_code INTEGER,
  duration_ms INTEGER,
  error_text TEXT
);

CREATE TABLE IF NOT EXISTS responses (
  id BIGSERIAL PRIMARY KEY,
  request_id BIGINT NOT NULL REFERENCES requests(id) ON DELETE CASCADE,
  received_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  payload JSONB NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_responses_request_id ON responses(request_id);
"""


def make_dsn(host: str, port: int, db: str, user: str, password: str) -> str:
    return f"host={host} port={port} dbname={db} user={user} password={password}"


def init_db(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.execute(DDL)
    conn.commit()


def insert_request(
    conn: psycopg.Connection,
    endpoint: str,
    query_params: dict[str, Any],
    status_code: Optional[int],
    duration_ms: Optional[int],
    error_text: Optional[str],
) -> int:
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO requests (endpoint, query_params, status_code, duration_ms, error_text)
            VALUES (%s, %s::jsonb, %s, %s, %s)
            RETURNING id
            """,
            (endpoint, json.dumps(query_params), status_code, duration_ms, error_text),
        )
        row = cur.fetchone()

    conn.commit()

    request_id = int(row[0]) if row else 0
    return request_id


def insert_response(
    conn: psycopg.Connection, request_id: int, payload: dict[str, Any]
) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO responses (request_id, payload)
            VALUES (%s, %s::jsonb)
            """,
            (request_id, json.dumps(payload)),
        )
    conn.commit()


def join_query_example(limit: int = 50) -> Tuple[str, Tuple[int]]:
    sql = """
    SELECT
      r.id,
      r.requested_at,
      r.endpoint,
      r.query_params,
      r.status_code,
      r.duration_ms,
      r.error_text,
      s.received_at,
      s.payload
    FROM requests r
    LEFT JOIN responses s ON s.request_id = r.id
    ORDER BY r.requested_at DESC
    LIMIT %s;
    """
    return sql, (limit,)
