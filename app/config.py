"""應用程式設定。

APP_ENV=production 時會強制檢查 SECRET_KEY 與 cookie 安全設定，避免用開發預設值上線。
"""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# .env 不進版控；缺檔時沿用下方的預設值
load_dotenv(BASE_DIR / ".env")

# 只能用於開發，check_production_config() 會擋掉帶著這個值上線
DEV_SECRET_KEY = "dev-only-change-me"


def _default_database_path() -> str:
    return str(BASE_DIR / "instance" / "app.sqlite3")


class Config:
    APP_ENV = os.environ.get("APP_ENV", "development")
    SECRET_KEY = os.environ.get("SECRET_KEY", DEV_SECRET_KEY)
    DATABASE = os.environ.get("DATABASE") or _default_database_path()

    # session cookie 安全性：JS 不可讀、限制跨站送出、HTTPS 時加上 Secure
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "0") == "1"

    # 分頁上限，避免前端一次撈爆整張表
    DEFAULT_PAGE_SIZE = 20
    MAX_PAGE_SIZE = 100


class TestConfig(Config):
    """測試用：固定 SECRET_KEY 並關閉 CSRF，DB 路徑由 conftest 覆寫成暫存檔。"""

    TESTING = True
    APP_ENV = "testing"
    SECRET_KEY = "test-secret-key"
    WTF_CSRF_ENABLED = False


def check_production_config(config) -> None:
    """正式環境的啟動前檢查；不符合就直接讓 create_app() 失敗。"""
    if str(config.get("APP_ENV", "")).lower() != "production":
        return

    if config.get("SECRET_KEY") in (None, "", DEV_SECRET_KEY):
        raise RuntimeError(
            "APP_ENV=production 但 SECRET_KEY 仍是開發預設值，請在 .env 設定隨機長字串後再啟動。"
        )
    if not config.get("SESSION_COOKIE_SECURE"):
        raise RuntimeError(
            "APP_ENV=production 應在 HTTPS 下運行，請設定 SESSION_COOKIE_SECURE=1。"
        )

