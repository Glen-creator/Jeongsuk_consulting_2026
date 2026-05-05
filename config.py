"""앱 설정. .env 파일에서 환경변수 읽기."""
import os
from pathlib import Path
from dotenv import load_dotenv

# 프로젝트 루트
ROOT = Path(__file__).resolve().parent

# .env 로드
load_dotenv(ROOT / ".env")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    PORT = int(os.environ.get("PORT", "5500"))
    DB_PATH = ROOT / os.environ.get("DB_PATH", "joro.db")
    BACKUP_DIR = ROOT / os.environ.get("BACKUP_DIR", "backups")
    SCHEMA_PATH = ROOT / "schema.sql"
    ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
    # AI 기본 모델
    AI_MODEL_DEFAULT = "claude-sonnet-4-5-20250929"
    AI_MODEL_LIGHT = "claude-haiku-4-5-20251001"
