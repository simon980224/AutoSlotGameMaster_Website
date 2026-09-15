"""測試共用 fixture。

每個測試都拿到全新的 SQLite 檔（tmp_path）與全新的 app 實例，測試間不會互相干擾。
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from app.config import TestConfig
from app.constants import ROLE_ADMIN, ROLE_SUPER_ADMIN, ROLE_USER
from app.db import init_db
from app.services import user_service

PASSWORD = "Password123!"


@pytest.fixture
def app(tmp_path):
    class _TestConfig(TestConfig):
        DATABASE = str(tmp_path / "test.sqlite3")

    application = create_app(_TestConfig)
    with application.app_context():
        init_db()
    return application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def seed(app):
    """典型的三層資料：一位超管、兩位管理員，各帶一位會員。

    admin_a / admin_b 分屬不同會員，用來驗證 scope 隔離。
    """
    with app.app_context():
        super_admin = user_service.create_user("super", "超級管理員", PASSWORD, ROLE_SUPER_ADMIN, None)
        admin_a = user_service.create_user("admin_a", "管理員 A", PASSWORD, ROLE_ADMIN, super_admin["id"])
        admin_b = user_service.create_user("admin_b", "管理員 B", PASSWORD, ROLE_ADMIN, super_admin["id"])
        user_a = user_service.create_user("user_a", "用戶 A", PASSWORD, ROLE_USER, admin_a["id"])
        user_b = user_service.create_user("user_b", "用戶 B", PASSWORD, ROLE_USER, admin_b["id"])

    return {
        "super_admin": super_admin,
        "admin_a": admin_a,
        "admin_b": admin_b,
        "user_a": user_a,
        "user_b": user_b,
    }


def login(client, username, password=PASSWORD):
    return client.post("/api/auth/login", json={"username": username, "password": password})


def error_code(response):
    return response.get_json()["error"]["code"]
