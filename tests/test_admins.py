"""/api/admins/* 的行為測試（管理員管理）。"""

from tests.conftest import PASSWORD, error_code, login


def test_super_admin_creates_admin(client, seed):
    login(client, "super")
    payload = {"username": "admin_c", "name": "管理員 C", "password": PASSWORD}
    created = client.post("/api/admins/create", json=payload).get_json()["data"]
    assert created["role"] == {"code": "ADMIN", "name": "管理員"}
    assert created["manager_id"] == seed["super_admin"]["id"]


def test_admin_cannot_list_admins(client, seed):
    login(client, "admin_a")
    response = client.get("/api/admins")
    assert response.status_code == 403
    assert error_code(response) == "FORBIDDEN"


def test_admin_can_list_own_managed_users(client, seed):
    login(client, "admin_a")
    data = client.get(f"/api/admins/users?id={seed['admin_a']['id']}").get_json()["data"]
    assert data["total"] == 1


def test_admin_cannot_list_other_admin_users(client, seed):
    login(client, "admin_a")
    response = client.get(f"/api/admins/users?id={seed['admin_b']['id']}")
    assert response.status_code == 403


def test_cannot_delete_admin_with_users(client, seed):
    login(client, "super")
    response = client.post("/api/admins/delete", json={"id": seed["admin_a"]["id"]})
    assert response.status_code == 400


def test_cannot_change_own_status(client, seed):
    login(client, "super")
    response = client.post("/api/admins/status", json={"id": seed["super_admin"]["id"], "status": False})
    assert response.status_code in (400, 403)
