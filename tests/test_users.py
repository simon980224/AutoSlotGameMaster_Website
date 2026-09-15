"""/api/users/* 的行為測試（會員管理）。"""

from tests.conftest import PASSWORD, error_code, login


def test_super_admin_sees_all_users(client, seed):
    login(client, "super")
    data = client.get("/api/users?page=1&page_size=20").get_json()["data"]
    assert data["total"] == 2


def test_admin_only_sees_owned_users(client, seed):
    login(client, "admin_a")
    data = client.get("/api/users").get_json()["data"]
    assert data["total"] == 1
    assert data["items"][0]["username"] == "user_a"


def test_admin_created_user_belongs_to_self(client, seed):
    login(client, "admin_a")
    payload = {"username": "user_c", "name": "用戶 C", "password": PASSWORD}
    created = client.post("/api/users/create", json=payload).get_json()["data"]
    assert created["manager_id"] == seed["admin_a"]["id"]
    assert created["role"] == {"code": "USER", "name": "會員"}
    assert created["status"] is True


def test_duplicate_username_rejected(client, seed):
    login(client, "super")
    payload = {"username": "user_a", "name": "重複", "password": PASSWORD}
    response = client.post("/api/users/create", json=payload)
    assert response.status_code == 400
    assert error_code(response) == "BAD_REQUEST"


def test_user_cannot_list_users(client, seed):
    login(client, "user_a")
    response = client.get("/api/users")
    assert response.status_code == 403
    assert error_code(response) == "FORBIDDEN"


def test_status_must_be_boolean(client, seed):
    login(client, "super")
    response = client.post("/api/users/status", json={"id": seed["user_a"]["id"], "status": "DISABLED"})
    assert response.status_code == 400


def test_list_filters_by_status(client, seed):
    login(client, "super")
    client.post("/api/users/status", json={"id": seed["user_a"]["id"], "status": False})

    disabled = client.get("/api/users?status=false").get_json()["data"]
    assert disabled["total"] == 1
    assert disabled["items"][0]["username"] == "user_a"

    active = client.get("/api/users?status=true").get_json()["data"]
    assert active["total"] == 1
    assert client.get("/api/users").get_json()["data"]["total"] == 2


def test_list_rejects_invalid_status_filter(client, seed):
    login(client, "super")
    assert client.get("/api/users?status=maybe").status_code == 400


def test_assign_manager(client, seed):
    login(client, "super")
    payload = {"id": seed["user_a"]["id"], "manager_id": seed["admin_b"]["id"]}
    assert client.post("/api/users/assign-manager", json=payload).status_code == 200

    detail = client.get(f"/api/users/detail?id={seed['user_a']['id']}").get_json()["data"]
    assert detail["manager_id"] == seed["admin_b"]["id"]


def test_assign_manager_rejects_non_admin_target(client, seed):
    login(client, "super")
    payload = {"id": seed["user_a"]["id"], "manager_id": seed["user_b"]["id"]}
    response = client.post("/api/users/assign-manager", json=payload)
    assert response.status_code == 400
