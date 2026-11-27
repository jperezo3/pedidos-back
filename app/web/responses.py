from datetime import datetime, timezone

from flask import jsonify, make_response
from werkzeug.exceptions import RequestEntityTooLarge

from app.config import APP_VERSION, HOSTNAME


def build_response(payload, status_code=200):
    payload["instancia_id"] = HOSTNAME
    payload["timestamp_consulta"] = datetime.now(timezone.utc).isoformat()
    resp = make_response(jsonify(payload), status_code)
    resp.headers["X-Instance-Id"] = HOSTNAME
    resp.headers["X-App-Version"] = APP_VERSION
    return resp


def register_error_handlers(app):
    @app.errorhandler(RequestEntityTooLarge)
    def request_too_large(_exc):
        return build_response({"error": "El archivo supera el limite de 1 MB"}, 413)
