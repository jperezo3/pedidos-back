import hmac
import json
import os
from functools import wraps

from flask import current_app, request

from app.web.responses import build_response


def check_write_credentials():
    secret = os.getenv("API_AUTH_CREDENTIALS")
    if not secret:
        current_app.logger.error("No esta configurado el secreto de autenticacion de la API")
        return build_response({"error": "Autenticacion no configurada"}, 503)

    try:
        expected = json.loads(secret)
        expected_username = expected["username"]
        expected_password = expected["password"]
    except (json.JSONDecodeError, KeyError, TypeError):
        current_app.logger.error("El secreto de autenticacion de la API tiene un formato invalido")
        return build_response({"error": "Autenticacion no configurada"}, 503)

    provided = request.authorization
    valid_credentials = (
        provided is not None
        and isinstance(provided.type, str)
        and provided.type.lower() == "basic"
        and isinstance(provided.username, str)
        and isinstance(provided.password, str)
        and isinstance(expected_username, str)
        and isinstance(expected_password, str)
        and hmac.compare_digest(
            provided.username.encode("utf-8"), expected_username.encode("utf-8")
        )
        and hmac.compare_digest(
            provided.password.encode("utf-8"), expected_password.encode("utf-8")
        )
    )
    if not valid_credentials:
        response = build_response({"error": "Usuario o contrasena incorrectos"}, 401)
        response.headers["WWW-Authenticate"] = 'Basic realm="pedidos"'
        return response
    return None


def require_auth(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        auth_error = check_write_credentials()
        if auth_error is not None:
            return auth_error
        return view(*args, **kwargs)

    return wrapper
