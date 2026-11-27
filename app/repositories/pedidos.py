from datetime import datetime, timezone

from psycopg import sql

from app.database import get_connection

FIELDS = ("id", "codigo_lote", "producto", "cantidad", "estado", "centro_origen")
COLUMNS = sql.SQL(", ").join(map(sql.Identifier, FIELDS))


def _touch_metadata(connection):
    connection.execute(
        "UPDATE app_metadata SET ultima_actualizacion = %s WHERE id = 1",
        (datetime.now(timezone.utc).isoformat(),),
    )


def load_data():
    with get_connection() as connection:
        metadata = connection.execute(
            """
            SELECT version_id, ultima_actualizacion
            FROM app_metadata
            WHERE id = 1
            """
        ).fetchone()
        if metadata is None:
            raise RuntimeError("No se encontro metadata inicial en la base de datos")

        pedidos = connection.execute(
            sql.SQL("SELECT {} FROM pedidos ORDER BY id").format(COLUMNS)
        ).fetchall()
        return {
            "version_id": metadata["version_id"],
            "ultima_actualizacion": metadata["ultima_actualizacion"],
            "pedidos": pedidos,
        }


def find_by_id(pedido_id):
    with get_connection() as connection:
        return connection.execute(
            sql.SQL("SELECT {} FROM pedidos WHERE id = %s").format(COLUMNS),
            (pedido_id,),
        ).fetchone()


def insert_many(pedidos):
    """Inserta todos los pedidos en una sola transaccion (todo o nada)."""
    query = sql.SQL("INSERT INTO pedidos ({}) VALUES ({})").format(
        COLUMNS, sql.SQL(", ").join([sql.Placeholder()] * len(FIELDS))
    )
    with get_connection() as connection:
        for pedido in pedidos:
            connection.execute(query, tuple(pedido[field] for field in FIELDS))
        _touch_metadata(connection)


def update(pedido_id, changes):
    """Actualiza los campos indicados. Devuelve None si el pedido no existe."""
    assignments = sql.SQL(", ").join(
        sql.SQL("{} = {}").format(sql.Identifier(field), sql.Placeholder())
        for field in changes
    )
    query = sql.SQL("UPDATE pedidos SET {} WHERE id = %s RETURNING {}").format(
        assignments, COLUMNS
    )
    with get_connection() as connection:
        pedido = connection.execute(query, (*changes.values(), pedido_id)).fetchone()
        if pedido is not None:
            _touch_metadata(connection)
        return pedido


def delete(pedido_id):
    """Elimina el pedido. Devuelve False si no existe."""
    with get_connection() as connection:
        deleted = connection.execute(
            "DELETE FROM pedidos WHERE id = %s RETURNING id", (pedido_id,)
        ).fetchone()
        if deleted is not None:
            _touch_metadata(connection)
        return deleted is not None
