import logging
import time
from typing import Any

import psycopg
import requests
from dotenv import load_dotenv

from app.config import get_settings
from app.db import init_db, insert_request, insert_response

API_URL = "https://api.frankfurter.app/latest"


def setup_logging() -> logging.Logger:
    logger = logging.getLogger("app")
    logger.setLevel(logging.INFO)

    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")

    sh = logging.StreamHandler()
    sh.setLevel(logging.INFO)
    sh.setFormatter(fmt)
    logger.addHandler(sh)

    eh = logging.FileHandler("errors.log", encoding="utf-8")
    eh.setLevel(logging.ERROR)
    eh.setFormatter(fmt)
    logger.addHandler(eh)

    return logger


def main() -> None:
    load_dotenv()
    s = get_settings()
    logger = setup_logging()

    dsn = f"host={s.pg_host} port={s.pg_port} dbname={s.pg_db} user={s.pg_user} password={s.pg_password}"
    with psycopg.connect(dsn) as conn:
        init_db(conn)
        logger.info("DB is ready")

        while True:
            started = time.perf_counter()
            endpoint = API_URL
            q = {"base": s.base_currency, "symbols": s.symbols}

            status_code = None
            duration_ms = None
            error_text = None
            payload: dict[str, Any] | None = None

            try:
                resp = requests.get(
                    API_URL,
                    params={"from": s.base_currency, "to": s.symbols},
                    timeout=s.request_timeout_seconds,
                )
                status_code = resp.status_code
                resp.raise_for_status()
                payload = resp.json()
            except requests.exceptions.Timeout as ex:
                error_text = f"Timeout: {ex}"
                logger.error(
                    "Timeout while calling API. endpoint=%s params=%s", endpoint, q
                )
            except requests.exceptions.RequestException as ex:
                error_text = f"RequestError: {ex}"
                logger.error(
                    "Request error while calling API. endpoint=%s params=%s",
                    endpoint,
                    q,
                )
            except Exception as ex:
                error_text = f"UnexpectedError: {ex}"
                logger.error("Unexpected error. endpoint=%s params=%s", endpoint, q)

            duration_ms = int((time.perf_counter() - started) * 1000)
            request_id = insert_request(
                conn, endpoint, q, status_code, duration_ms, error_text
            )

            if payload is not None:
                insert_response(conn, request_id, payload)
                logger.info(
                    "Saved rates. request_id=%s base=%s symbols=%s duration_ms=%s",
                    request_id,
                    s.base_currency,
                    s.symbols,
                    duration_ms,
                )
            else:
                logger.info(
                    "Saved request with error. request_id=%s duration_ms=%s",
                    request_id,
                    duration_ms,
                )

            time.sleep(max(1, s.interval_minutes) * 60)


if __name__ == "__main__":
    main()
