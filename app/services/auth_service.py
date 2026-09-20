"""登入、登出、目前使用者、密碼處理。

session 只存 user id；每次讀取都重新查 DB，因此帳號被停用或刪除時，
既有的登入狀態會在下一個請求立即失效。
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from flask import g, session
from werkzeug.security import check_password_hash, generate_password_hash

from app.constants import SESSION_USER_ID_KEY
from app.db import get_db
from app.errors.handlers import bad_request, unauthorized
from app.models.user import row_to_user

TAIPEI = timezone(timedelta(hours=8))


def now_iso() -> str:
    """所有時間欄位的唯一來源，固定 ISO 8601 + 台北時區。"""
    return datetime.now(TAIPEI).isoformat(timespec="seconds")


def today() -> str:
    """公告「今日不再顯示」等以日期為單位比對的唯一來源，固定台北時區的 YYYY-MM-DD。"""
    return datetime.now(TAIPEI).date().isoformat()


def hash_password(raw_password: str) -> str:
    return generate_password_hash(raw_password)


def _find_row_by_username(username: str):
    sql = "SELECT * FROM users WHERE username = ?"
    return get_db().execute(sql, (username,)).fetchone()


def _find_row_by_id(user_id: str):
    sql = "SELECT * FROM users WHERE id = ?"
    return get_db().execute(sql, (user_id,)).fetchone()


def login(username: str, password: str) -> dict:
    row = _find_row_by_username(username)
    # 帳號不存在與密碼錯誤回同一則訊息，避免洩漏帳號是否存在
    if row is None or not check_password_hash(row["password_hash"], password):
        raise unauthorized("帳號或密碼錯誤")
    if not bool(row["status"]):
        raise unauthorized("帳號已停用")

    # 重新產生 session，避免 session fixation
    session.clear()
    session[SESSION_USER_ID_KEY] = row["id"]
    g.pop("current_user", None)
    return row_to_user(row)


def logout() -> None:
    session.clear()
    g.pop("current_user", None)


def current_user() -> dict | None:
    """取目前登入者；同一個 request 內只查一次 DB。"""
    if "current_user" in g:
        return g.current_user

    user_id = session.get(SESSION_USER_ID_KEY)
    user = None
    if user_id is not None:
        row = _find_row_by_id(user_id)
        if row is not None and bool(row["status"]):
            user = row_to_user(row)
        else:
            # 帳號已被刪除或停用，直接作廢 session
            session.clear()

    g.current_user = user
    return user


def change_password(user_id: str, old_password: str, new_password: str) -> None:
    row = _find_row_by_id(user_id)
    if row is None or not check_password_hash(row["password_hash"], old_password):
        raise bad_request("舊密碼不正確")

    db = get_db()
    sql = "UPDATE users SET password_hash = ?, updated_at = ?, updated_by = ? WHERE id = ?"
    db.execute(sql, (hash_password(new_password), now_iso(), user_id, user_id))
    db.commit()
