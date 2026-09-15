"""登入、登出與 session 相關測試。"""

from app.services import user_service
from tests.conftest import error_code, login


def test_login_success(client, seed):
    response = login(client, "super")
    assert response.status_code == 200
    assert response.get_json()["data"]["user"]["role"] == {"code": "SUPER_ADMIN", "name": "超級管理員"}


def test_login_wrong_password(client, seed):
    response = login(client, "super", "wrong-password")
    assert response.status_code == 401
    assert error_code(response) == "UNAUTHORIZED"


def test_login_disabled_account(app, client, seed):
    with app.app_context():
        user_service.set_status(seed["user_a"]["id"], False, seed["super_admin"]["id"])

    response = login(client, "user_a")
    assert response.status_code == 401
    assert error_code(response) == "UNAUTHORIZED"


def test_me_requires_login(client, seed):
    response = client.get("/api/auth/me")
    assert response.status_code == 401
    assert error_code(response) == "UNAUTHORIZED"


def test_logout_clears_session(client, seed):
    login(client, "super")
    assert client.post("/api/auth/logout").status_code == 200
    assert client.get("/api/auth/me").status_code == 401


def test_password_never_returned(client, seed):
    body = login(client, "super").get_json()
    assert "password" not in body["data"]["user"]
    assert "password_hash" not in body["data"]["user"]
