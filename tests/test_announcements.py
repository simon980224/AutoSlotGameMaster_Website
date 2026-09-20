"""/api/announcements/* 的行為測試（公告管理）。"""

from app.services import announcement_service
from tests.conftest import error_code, login


def test_super_admin_creates_announcement(client, seed):
    login(client, "super")
    payload = {"title": "維護公告", "content": "本週六凌晨進行系統維護。"}
    created = client.post("/api/announcements/create", json=payload).get_json()["data"]
    assert created["title"] == "維護公告"
    assert created["is_active"] is True


def test_admin_and_user_cannot_write(client, seed):
    for username in ("admin_a", "user_a"):
        login(client, username)
        response = client.post("/api/announcements/create", json={"content": "test"})
        assert response.status_code == 403
        assert error_code(response) == "FORBIDDEN"


def test_admin_and_user_cannot_list_management_view(client, seed):
    login(client, "admin_a")
    response = client.get("/api/announcements")
    assert response.status_code == 403


def test_any_logged_in_role_can_read_active_announcements(client, seed):
    login(client, "super")
    client.post("/api/announcements/create", json={"content": "公告內容"})

    for username in ("super", "admin_a", "user_a"):
        login(client, username)
        data = client.get("/api/announcements/active").get_json()["data"]
        assert len(data["items"]) == 1
        assert data["dismissed_today"] is False


def test_inactive_announcement_excluded_from_active(client, seed):
    login(client, "super")
    created = client.post("/api/announcements/create", json={"content": "公告內容"}).get_json()["data"]
    client.post("/api/announcements/status", json={"id": created["id"], "status": False})

    data = client.get("/api/announcements/active").get_json()["data"]
    assert data["items"] == []


def test_update_and_delete_announcement(client, seed):
    login(client, "super")
    created = client.post("/api/announcements/create", json={"content": "舊內容"}).get_json()["data"]

    updated = client.post("/api/announcements/update", json={
        "id": created["id"], "title": "新標題", "content": "新內容",
    }).get_json()["data"]
    assert updated["title"] == "新標題"
    assert updated["content"] == "新內容"

    delete_response = client.post("/api/announcements/delete", json={"id": created["id"]})
    assert delete_response.status_code == 200
    assert client.get("/api/announcements/active").get_json()["data"]["items"] == []


def test_dismiss_today_hides_popup_until_next_day(client, seed, app, monkeypatch):
    login(client, "super")
    client.post("/api/announcements/create", json={"content": "公告內容"})

    login(client, "user_a")
    client.post("/api/announcements/dismiss-today")
    data = client.get("/api/announcements/active").get_json()["data"]
    assert data["dismissed_today"] is True

    # 換日後即使不重新操作也應該恢復顯示
    monkeypatch.setattr(announcement_service, "today", lambda: "2999-01-01")
    data = client.get("/api/announcements/active").get_json()["data"]
    assert data["dismissed_today"] is False


def test_dismiss_today_is_per_user(client, seed):
    login(client, "super")
    client.post("/api/announcements/create", json={"content": "公告內容"})
    client.post("/api/announcements/dismiss-today")

    login(client, "admin_a")
    data = client.get("/api/announcements/active").get_json()["data"]
    assert data["dismissed_today"] is False
