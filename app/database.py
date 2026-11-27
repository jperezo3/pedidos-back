import json
import os
from datetime import datetime, timezone

import psycopg
from psycopg.rows import dict_row


def get_connection():
    credentials = json.loads(os.environ["DB_CREDENTIALS"])
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.environ["DB_NAME"],
        user=credentials["username"],
        password=credentials["password"],
        connect_timeout=5,
        row_factory=dict_row,
    )


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS pedidos (
                id TEXT PRIMARY KEY,
                codigo_lote TEXT NOT NULL,
                producto TEXT NOT NULL,
                cantidad INTEGER NOT NULL,
                estado TEXT NOT NULL,
                centro_origen TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS app_metadata (
                id SMALLINT PRIMARY KEY CHECK (id = 1),
                version_id TEXT NOT NULL,
                ultima_actualizacion TEXT NOT NULL
            )
        """)
        connection.execute(
            """
            INSERT INTO app_metadata (id, version_id, ultima_actualizacion)
            VALUES (1, %s, %s)
            ON CONFLICT (id) DO NOTHING
            """,
            ("1.0", datetime.now(timezone.utc).isoformat()),
        )
