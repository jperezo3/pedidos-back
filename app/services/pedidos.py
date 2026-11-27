import json

import psycopg

from app.repositories import pedidos as repository

TEXT_FIELDS = ("id", "codigo_lote", "producto", "estado", "centro_origen")
EDITABLE_FIELDS = ("codigo_lote", "producto", "cantidad", "estado", "centro_origen")


class PedidoError(Exception):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _is_valid_text(value):
    return isinstance(value, str) and bool(value.strip())


def _is_valid_quantity(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def consultar_estado():
    data = repository.load_data()
    return {
        "status": "healthy",
        "version_datos": data["version_id"],
        "total_pedidos": len(data["pedidos"]),
    }


def consultar_pedidos():
    data = repository.load_data()
    return {
        "version_datos": data["version_id"],
        "ultima_actualizacion": data["ultima_actualizacion"],
        "total": len(data["pedidos"]),
        "pedidos": data["pedidos"],
    }


def consultar_pedido(pedido_id):
    pedido = repository.find_by_id(pedido_id)
    if pedido is None:
        raise PedidoError("Pedido no encontrado", 404)
    return pedido


def crear_pedido(pedido):
    if not isinstance(pedido, dict):
        raise PedidoError("El cuerpo debe ser un objeto JSON (Content-Type application/json)")
    if any(field not in pedido for field in repository.FIELDS):
        raise PedidoError("Al pedido le faltan campos")
    if not all(_is_valid_text(pedido[field]) for field in TEXT_FIELDS):
        raise PedidoError("Los campos de texto del pedido son invalidos")
    if not _is_valid_quantity(pedido["cantidad"]):
        raise PedidoError("La cantidad del pedido debe ser un entero positivo")

    nuevo = {field: pedido[field] for field in repository.FIELDS}
    try:
        repository.insert_many([nuevo])
    except psycopg.errors.UniqueViolation:
        raise PedidoError("El pedido ya existe", 409)
    return nuevo


def validar_pedidos(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get("pedidos"), list):
        raise PedidoError("El JSON debe ser un objeto con una lista 'pedidos'")

    pedidos = payload["pedidos"]
    if not pedidos:
        raise PedidoError("La lista 'pedidos' no puede estar vacia")

    seen_ids = set()
    for index, pedido in enumerate(pedidos):
        if not isinstance(pedido, dict):
            raise PedidoError(f"El pedido en la posicion {index} debe ser un objeto")
        if any(field not in pedido for field in repository.FIELDS):
            raise PedidoError(f"Al pedido en la posicion {index} le faltan campos")
        if not all(_is_valid_text(pedido[field]) for field in TEXT_FIELDS):
            raise PedidoError(f"Los campos de texto del pedido {index} son invalidos")
        if not _is_valid_quantity(pedido["cantidad"]):
            raise PedidoError(f"La cantidad del pedido {index} debe ser un entero positivo")
        if pedido["id"] in seen_ids:
            raise PedidoError(f"El archivo contiene un ID repetido: {pedido['id']}", 409)
        seen_ids.add(pedido["id"])
    return pedidos


def importar_pedidos(contenido):
    try:
        payload = json.loads(contenido)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise PedidoError("El archivo no contiene JSON valido")

    pedidos = validar_pedidos(payload)
    try:
        repository.insert_many(pedidos)
    except psycopg.errors.UniqueViolation:
        raise PedidoError(
            "Uno o mas pedidos ya existen; no se importo ningun pedido", 409
        )
    return {"insertados": len(pedidos), "ids": [pedido["id"] for pedido in pedidos]}


def actualizar_pedido(pedido_id, changes):
    if not isinstance(changes, dict) or not changes:
        raise PedidoError("El cuerpo debe ser un objeto JSON con al menos un campo")
    if any(field not in EDITABLE_FIELDS for field in changes):
        raise PedidoError(f"Solo se pueden modificar: {', '.join(EDITABLE_FIELDS)}")
    for field, value in changes.items():
        if field == "cantidad":
            if not _is_valid_quantity(value):
                raise PedidoError("La cantidad del pedido debe ser un entero positivo")
        elif not _is_valid_text(value):
            raise PedidoError("Los campos de texto del pedido son invalidos")

    pedido = repository.update(pedido_id, changes)
    if pedido is None:
        raise PedidoError("Pedido no encontrado", 404)
    return pedido


def eliminar_pedido(pedido_id):
    if not repository.delete(pedido_id):
        raise PedidoError("Pedido no encontrado", 404)
