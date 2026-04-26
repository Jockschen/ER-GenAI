import os
import tempfile

from dotenv import load_dotenv


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))
IS_VERCEL = bool(os.getenv("VERCEL"))
WRITABLE_BASE_DIR = tempfile.gettempdir() if IS_VERCEL else BASE_DIR


class Config:
    """Centralized Flask and service configuration."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(WRITABLE_BASE_DIR, 'er_genai.db' if IS_VERCEL else os.path.join('instance', 'er_genai.db'))}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    QWEN_KEY = os.getenv("QWEN_KEY") or os.getenv("QWEN_API_KEY", "")
    QWEN_BASE_URL = os.getenv("QWEN_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
    QWEN_MODEL = os.getenv("QWEN_MODEL", "qwen3.6-plus")
