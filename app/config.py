import os
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


def get_env(name: str, default: str) -> str:
    return os.getenv(name, default)


SECRET_KEY = get_env("SECRET_KEY", "dev-only-change-this-secret")
ALGORITHM = get_env("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(get_env("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

ADMIN_USERNAME = get_env("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = get_env("ADMIN_PASSWORD", "admin")

OLLAMA_BASE_URL = get_env("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = get_env("OLLAMA_MODEL", "qwen2.5:1.5b")
OLLAMA_TIMEOUT_SECONDS = int(get_env("OLLAMA_TIMEOUT_SECONDS", "120"))

UPLOAD_DIR = Path(get_env("UPLOAD_DIR", "uploads"))
MAX_FILE_SIZE_BYTES = int(get_env("MAX_FILE_SIZE_BYTES", str(10 * 1024 * 1024)))
