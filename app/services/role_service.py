"""角色資料存取；中文名稱與階級一律來自 roles 表，程式不得寫死。"""

from __future__ import annotations

from flask import g

from app.db import get_db
from app.errors.handlers import bad_request


def _all_roles() -> dict:
    """整張 roles 表很小，每個 request 讀一次就快取在 g 裡。"""
    if "roles" not in g:
        sql = "SELECT code, name, level FROM roles ORDER BY sort_order"
        roles = {}
        for row in get_db().execute(sql).fetchall():
            roles[row["code"]] = {"code": row["code"], "name": row["name"], "level": row["level"]}
        g.roles = roles
    return g.roles


def get(code: str) -> dict:
    role = _all_roles().get(code)
    if role is None:
        raise bad_request("未知的角色")
    return role


def level(code: str) -> int:
    return get(code)["level"]


def find_by_level(target_level: int) -> dict | None:
    """依階級找角色；用來推導「上層應該是哪個角色」，找不到回 None。"""
    for role in _all_roles().values():
        if role["level"] == target_level:
            return role
    return None
