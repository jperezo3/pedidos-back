import os

import psycopg
from flask import Blueprint, current_app, request

from app.config import APP_VERSION, HOSTNAME
from app.services import pedidos as service
from app.services.pedidos import PedidoError
from app.web.auth import require_auth
from app.web.responses import build_response

pedidos_bp = Blueprint("pedidos", __name__)


@pedidos_bp.errorhandler(PedidoError)
def handle_pedido_error(exc):
    return build_response({"error": exc.message}, exc.status_code)


def database_error(exc, action, message):
    current_app.logger.error(f"[{HOSTNAME}] Error {action} en la base de datos: {exc}")
    return build_response({"error": message}, 500)


@pedidos_bp.route("/", methods=["GET"])
def home():
    current_app.logger.info(f"[{HOSTNAME}] Consulta a ruta raiz /")
    return build_response({
        "servicio": "API de Consulta de Pedidos",
        "version_app": APP_VERSION,
        "rutas_disponibles": [
            "/", "/health", "/pedidos", "/pedidos/<id>", "/pedidos/bulk"
        ],
        "base_datos_configurada": os.getenv("DB_NAME", "pedidos")
    })


@pedidos_bp.route("/health", methods=["GET"])
def health():
    try:
        return build_response(service.consultar_estado(), 200)
    except Exception as exc:
        current_app.logger.error(f"[{HOSTNAME}] Fallo en healthcheck: {exc}")
        return build_response({"status": "unhealthy", "detalle": str(exc)}, 503)


@pedidos_bp.route("/pedidos", methods=["GET"])
def get_pedidos():
    try:
        data = service.consultar_pedidos()
    except psycopg.Error as exc:
        return database_error(exc, "consultando", "Base de datos no disponible")
    current_app.logger.info(
        f"[{HOSTNAME}] Consulta exitosa de {data['total']} pedidos (version: {data['version_datos']})"
    )
    return build_response(data, 200)


@pedidos_bp.route("/pedidos/<pedido_id>", methods=["GET"])
def get_pedido(pedido_id):
    try:
        pedido = service.consultar_pedido(pedido_id)
    except psycopg.Error as exc:
        return database_error(exc, "consultando", "Base de datos no disponible")
    return build_response({"pedido": pedido}, 200)


@pedidos_bp.route("/pedidos", methods=["POST"])
@require_auth
def create_pedido():
    body = request.get_json(silent=True)
    try:
        pedido = service.crear_pedido(body)
    except psycopg.Error as exc:
        return database_error(exc, "guardando pedidos", "No se pudo guardar el pedido")
    return build_response({"pedido": pedido}, 201)


@pedidos_bp.route("/pedidos/bulk", methods=["POST"])
@require_auth
def upload_pedidos():
    upload = request.files.get("file")
    if upload is None or not upload.filename:
        return build_response({"error": "Adjunta un archivo en el campo 'file'"}, 400)
    if not upload.filename.lower().endswith(".json"):
        return build_response({"error": "El archivo debe tener extension .json"}, 415)

    try:
        result = service.importar_pedidos(upload.read())
    except psycopg.Error as exc:
        return database_error(exc, "guardando pedidos", "No se pudieron guardar los pedidos")
    return build_response(result, 201)


@pedidos_bp.route("/pedidos/<pedido_id>", methods=["PATCH"])
@require_auth
def update_pedido(pedido_id):
    body = request.get_json(silent=True)
    try:
        pedido = service.actualizar_pedido(pedido_id, body)
    except psycopg.Error as exc:
        return database_error(exc, "actualizando pedidos", "No se pudo actualizar el pedido")
    return build_response({"pedido": pedido}, 200)


@pedidos_bp.route("/pedidos/<pedido_id>", methods=["DELETE"])
@require_auth
def delete_pedido(pedido_id):
    try:
        service.eliminar_pedido(pedido_id)
    except psycopg.Error as exc:
        return database_error(exc, "eliminando pedidos", "No se pudo eliminar el pedido")
    return build_response({"eliminado": pedido_id}, 200)
