import logging
import os

from app import create_app
from app.config import HOSTNAME
from app.database import initialize_database

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    initialize_database()
    app.logger.info(f"[{HOSTNAME}] Iniciando servicio en puerto {port} con datos en RDS")
    app.run(host="0.0.0.0", port=port)
