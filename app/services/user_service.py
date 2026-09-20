"""User / Admin 的資料存取與商業規則。

職責分工：
    validation.py  欄位格式
    permissions.py 調用者能不能動這筆資料
    本模組        資料本身合不合法（歸屬關係、帳號重複、刪除限制）

對外一律回 row_to_user() 轉換過的 dict，不曝露 sqlite3.Row 與 password_hash。
"""

from __future__ import annotations

import sqlite3
import uuid

from app.constants import ROLE_ADMIN, ROLE_SUPER_ADMIN, ROLE_USER
from app.db import get_db
from app.errors.handlers import bad_request
from app.models.user import row_to_user, rows_to_users
from app.services import role_service
from app.services.auth_service import hash_password, now_iso

INSERT_SQL = """
INSERT INTO users (
    id, username, password_hash, name, role, status, manager_id,
    created_at, updated_at, created_by, updated_by
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""


def new_id() -> str:
    return str(uuid.uuid4())


def find_row(user_id: str):
    return get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def get_row(user_id: str):
    row = find_row(user_id)
    if row is None:
        raise bad_request("找不到指定的使用者")
    return row


def get_user(user_id: str) -> dict:
    return row_to_user(get_row(user_id))


def list_users(
    roles,
    page: int,
    page_size: int,
    search: str,
    manager_id: str | None = None,
    status: bool | None = None,
) -> dict:
    """依角色與選填條件分頁查詢。

    manager_id 是 ADMIN 的 scope 限制（只看得到自己的會員），由呼叫端帶入。
    """
    conditions = []
    params: list = []

    # 位子數量來自 roles 長度，不含使用者輸入，可安全以 f-string 組合
    role_placeholders = ", ".join("?" for _ in roles)
    conditions.append(f"role IN ({role_placeholders})")
    params.extend(roles)

    if manager_id is not None:
        conditions.append("manager_id = ?")
        params.append(manager_id)

    if status is not None:
        conditions.append("status = ?")
        params.append(1 if status else 0)

    if search:
        conditions.append("(username LIKE ? OR name LIKE ?)")
        keyword = f"%{search}%"
        params.append(keyword)
        params.append(keyword)

    where = " WHERE " + " AND ".join(conditions)
    db = get_db()
    # 先算總數再取當頁，前端才能算出最後一頁
    total = db.execute(f"SELECT COUNT(*) AS total FROM users{where}", params).fetchone()["total"]

    # 同秒建立的資料再以 id 排序，避免分頁時順序不穩定
    list_sql = f"SELECT * FROM users{where} ORDER BY created_at DESC, id ASC LIMIT ? OFFSET ?"
    rows = db.execute(list_sql, [*params, page_size, (page - 1) * page_size]).fetchall()

    return {
        "items": rows_to_users(rows),
        "total": total,
        "page": page,
        "page_size": page_size,
    }


def assert_valid_manager(manager_id: str, target_role: str) -> None:
    """上層的 level 必須剛好比目標角色高一階。"""
    expected = role_service.find_by_level(role_service.level(target_role) - 1)
    if expected is None:
        raise bad_request("此角色沒有可指派的上層")

    row = find_row(manager_id)
    if row is None or row["role"] != expected["code"]:
        raise bad_request(f"manager_id 必須指向一位{expected['name']}")
    if not bool(row["status"]):
        raise bad_request(f"不可指派給已停用的{expected['name']}")


def create_user(
    username: str,
    name: str,
    password: str,
    role: str,
    manager_id: str | None,
    actor_id: str | None = None,
) -> dict:
    # 最高階沒有上層；其餘角色有帶 manager_id 才驗證（允許先建立、後指派）
    if role == ROLE_SUPER_ADMIN:
        manager_id = None
    elif manager_id is not None:
        assert_valid_manager(manager_id, role)

    user_id = new_id()
    timestamp = now_iso()
    db = get_db()
    try:
        db.execute(
            INSERT_SQL,
            (
                user_id, username, hash_password(password), name, role, 1, manager_id,
                timestamp, timestamp, actor_id, actor_id,
            ),
        )
    except sqlite3.IntegrityError:
        # username 有 UNIQUE 約束，交給 DB 判斷可避免先查再寫的競合
        raise bad_request("帳號已存在")
    db.commit()
    return get_user(user_id)


def update_name(user_id: str, name: str, actor_id: str | None = None) -> dict:
    get_row(user_id)
    db = get_db()
    sql = "UPDATE users SET name = ?, updated_at = ?, updated_by = ? WHERE id = ?"
    db.execute(sql, (name, now_iso(), actor_id, user_id))
    db.commit()
    return get_user(user_id)


def set_status(user_id: str, status: bool, actor_id: str) -> dict:
    # 防止把自己停用後沒人能再啟用
    if user_id == actor_id:
        raise bad_request("不可變更自己的帳號狀態")
    get_row(user_id)
    db = get_db()
    sql = "UPDATE users SET status = ?, updated_at = ?, updated_by = ? WHERE id = ?"
    db.execute(sql, (1 if status else 0, now_iso(), actor_id, user_id))
    db.commit()
    return get_user(user_id)


def delete_user(user_id: str, actor_id: str) -> None:
    if user_id == actor_id:
        raise bad_request("不可刪除自己的帳號")
    row = get_row(user_id)
    if row["role"] == ROLE_SUPER_ADMIN:
        raise bad_request("不可刪除超級管理員")
    # manager_id 是 FK，直接刪會讓所屬會員成為孤兒資料
    if row["role"] == ROLE_ADMIN and count_managed_users(user_id) > 0:
        raise bad_request("該管理員仍有所屬會員，請先重新指派")

    db = get_db()
    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    db.commit()


def assign_manager(user_id: str, manager_id: str, actor_id: str | None = None) -> dict:
    """指派會員的所屬管理員；存意地不支援改管理員的上層。"""
    row = get_row(user_id)
    if row["role"] != ROLE_USER:
        raise bad_request("只有會員可以被指派管理員")
    assert_valid_manager(manager_id, ROLE_USER)

    db = get_db()
    sql = "UPDATE users SET manager_id = ?, updated_at = ?, updated_by = ? WHERE id = ?"
    db.execute(sql, (manager_id, now_iso(), actor_id, user_id))
    db.commit()
    return get_user(user_id)


def count_managed_users(manager_id: str) -> int:
    sql = "SELECT COUNT(*) AS total FROM users WHERE manager_id = ?"
    return get_db().execute(sql, (manager_id,)).fetchone()["total"]


# 組織架構樹一次撈完、不分頁；管理員/會員規模不大，這裡不需要 MAX_PAGE_SIZE 的分頁上限
TREE_FETCH_LIMIT = 1000


def _leaf_node(user: dict) -> dict:
    return {"user": user, "children": []}


def _managed_users(manager_id: str) -> list[dict]:
    return list_users([ROLE_USER], 1, TREE_FETCH_LIMIT, "", manager_id)["items"]


def get_org_tree(actor: dict) -> dict:
    """依身份組出管理員/會員的階層樹；USER 沒有下屬，回傳沒有子節點的樹。"""
    role = actor["role"]["code"]

    if role == ROLE_SUPER_ADMIN:
        admins = list_users([ROLE_ADMIN], 1, TREE_FETCH_LIMIT, "")["items"]
        children = [
            {"user": admin, "children": [_leaf_node(user) for user in _managed_users(admin["id"])]}
            for admin in admins
        ]
    elif role == ROLE_ADMIN:
        children = [_leaf_node(user) for user in _managed_users(actor["id"])]
    else:
        children = []

    return {"user": actor, "children": children}
