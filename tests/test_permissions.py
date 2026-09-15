"""Role + Scope 的邊界測試：驗證「看不到、改不到別人的資料」。"""

from tests.conftest import error_code, login


def test_admin_cannot_view_other_admins_user(client, seed):
    login(client, "admin_a")
    response = client.get(f"/api/users/detail?id={seed['user_b']['id']}")
    assert response.status_code == 403
    assert error_code(response) == "FORBIDDEN"


def test_admin_cannot_modify_other_admins_user(client, seed):
    login(client, "admin_a")
    response = client.post("/api/users/update", json={"id": seed["user_b"]["id"], "name": "偷改"})
    assert response.status_code == 403


def test_user_can_view_and_update_self(client, seed):
    login(client, "user_a")
    assert client.get(f"/api/users/detail?id={seed['user_a']['id']}").status_code == 200

    updated = client.post("/api/me/update", json={"name": "新名稱"}).get_json()["data"]
    assert updated["name"] == "新名稱"


def test_user_cannot_change_status(client, seed):
    login(client, "user_a")
    response = client.post("/api/users/status", json={"id": seed["user_a"]["id"], "status": False})
    assert response.status_code == 403


def test_user_cannot_delete(client, seed):
    login(client, "user_a")
    response = client.post("/api/users/delete", json={"id": seed["user_b"]["id"]})
    assert response.status_code == 403


def test_update_request_cannot_change_manager(client, seed):
    login(client, "admin_a")
    payload = {"id": seed["user_a"]["id"], "name": "改名", "manager_id": seed["admin_b"]["id"]}
    updated = client.post("/api/users/update", json=payload).get_json()["data"]
    assert updated["manager_id"] == seed["admin_a"]["id"]
