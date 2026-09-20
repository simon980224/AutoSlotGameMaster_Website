"""/api/dashboard/* 的行為測試（首頁儀表板）。"""

from tests.conftest import error_code, login


def test_requires_login(client):
    response = client.get("/api/dashboard/org-tree")
    assert response.status_code == 401
    assert error_code(response) == "UNAUTHORIZED"


def test_super_admin_sees_full_tree(client, seed):
    login(client, "super")
    tree = client.get("/api/dashboard/org-tree").get_json()["data"]

    assert tree["user"]["id"] == seed["super_admin"]["id"]
    admin_ids = {node["user"]["id"] for node in tree["children"]}
    assert admin_ids == {seed["admin_a"]["id"], seed["admin_b"]["id"]}

    admin_a_node = next(node for node in tree["children"] if node["user"]["id"] == seed["admin_a"]["id"])
    assert [child["user"]["id"] for child in admin_a_node["children"]] == [seed["user_a"]["id"]]


def test_admin_sees_only_own_users(client, seed):
    login(client, "admin_a")
    tree = client.get("/api/dashboard/org-tree").get_json()["data"]

    assert tree["user"]["id"] == seed["admin_a"]["id"]
    assert [child["user"]["id"] for child in tree["children"]] == [seed["user_a"]["id"]]


def test_user_has_no_children(client, seed):
    login(client, "user_a")
    tree = client.get("/api/dashboard/org-tree").get_json()["data"]

    assert tree["user"]["id"] == seed["user_a"]["id"]
    assert tree["children"] == []
