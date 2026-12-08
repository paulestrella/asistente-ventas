import argparse
import logging
from pathlib import Path

import psycopg


MIGRATION_FILE = (
    Path(__file__).parent / "migraciones" / "001_catalogo_y_pedidos.sql"
)
MIGRATION_SQL = MIGRATION_FILE.read_text(encoding="utf-8")


def _apply_migration(connection: psycopg.Connection) -> None:
    connection.execute(MIGRATION_SQL)


def _database_url() -> str:
    from config import settings

    return settings.database_url.get_secret_value()


def _check_idempotency(database_url: str) -> None:
    with psycopg.connect(database_url, autocommit=True) as connection:
        connection.execute("BEGIN")
        try:
            connection.execute("SET LOCAL statement_timeout = '15s'")
            _apply_migration(connection)
            _apply_migration(connection)
        finally:
            connection.execute("ROLLBACK")


def main() -> None:
    parser = argparse.ArgumentParser(description="Aplica la migración inicial.")
    parser.add_argument(
        "--check-idempotency",
        action="store_true",
        help="ejecuta la migración dos veces y revierte todos los cambios",
    )
    args = parser.parse_args()
    database_url = _database_url()

    if args.check_idempotency:
        _check_idempotency(database_url)
        logging.info("Migración ejecutada dos veces y revertida correctamente.")
        return

    with psycopg.connect(database_url) as connection:
        _apply_migration(connection)
    logging.info("Migración aplicada correctamente.")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
