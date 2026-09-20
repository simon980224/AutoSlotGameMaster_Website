"""User 資料表與 API 契約之間的轉換。

DB 的 status 是 INTEGER 0/1，對外一律是 bool；role 對外是 {code, name} 物件；
password_hash 絕不外流。
"""

from __future__ import annotations

import sqlite3
from typing import Any

from app.services import role_service


def row_to_user(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    role = role_service.get(row["role"])
    return {
        "id": row["id"],
        "username": row["username"],
        "name": row["name"],
        "role": {"code": role["code"], "name": role["name"]},
        "status": bool(row["status"]),
        "manager_id": row["manager_id"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "created_by": row["created_by"],
        "updated_by": row["updated_by"],
    }


def rows_to_users(rows) -> list[dict[str, Any]]:
    users: list[dict[str, Any]] = []
    for row in rows:
        users.append(row_to_user(row))
    return users
