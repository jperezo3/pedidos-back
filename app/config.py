import os
import socket

HOSTNAME = socket.gethostname()
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
