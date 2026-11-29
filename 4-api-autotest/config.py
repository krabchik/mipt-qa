import os


BASE_URL = os.getenv("BASE_URL", "http://localhost:8080")
TIMEOUT = float(os.getenv("HTTP_TIMEOUT", "10"))
