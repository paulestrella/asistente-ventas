import re

import migrar
from modelos import EstadoPedido


def test_estados_sql_coinciden_con_el_modelo():
    sql = migrar.MIGRATION_SQL
    match = re.search(r"estado IN\s*\(([^)]*)\)", sql, re.IGNORECASE)

    assert match is not None
    estados_sql = set(re.findall(r"'([^']+)'", match.group(1)))
    assert estados_sql == {estado.value for estado in EstadoPedido}


def test_comprobacion_ejecuta_migracion_dos_veces_y_revierte(monkeypatch):
    sentencias = []

    class ConexionFalsa:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def execute(self, sentencia):
            sentencias.append(sentencia)

    def conectar(database_url, *, autocommit):
        assert database_url == "postgresql://test"
        assert autocommit is True
        return ConexionFalsa()

    monkeypatch.setattr(migrar.psycopg, "connect", conectar)

    migrar._check_idempotency("postgresql://test")

    assert sentencias == [
        "BEGIN",
        "SET LOCAL statement_timeout = '15s'",
        migrar.MIGRATION_SQL,
        migrar.MIGRATION_SQL,
        "ROLLBACK",
    ]
