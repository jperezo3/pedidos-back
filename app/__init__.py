from flask import Flask
from app.routes.pedidos import pedidos_bp
from app.web.metrics import register_metrics
from app.web.responses import register_error_handlers


def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024

    register_metrics(app)
    register_error_handlers(app)
    app.register_blueprint(pedidos_bp)

    return app
