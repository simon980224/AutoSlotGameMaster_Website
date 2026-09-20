"""Announcement 的資料存取與商業規則。

職責分工比照 user_service.py：
    validation.py  欄位格式
    本模組        資料本身（是否存在）與 CRUD

對外一律回 row_to_announcement() 轉換過的 dict。
"""

from __future__ import annotations

import uuid

from app.db import get_db
from app.errors.handlers import bad_request
from app.models.announcement import row_to_announcement, rows_to_announcements
from app.services.auth_service import now_iso, today

INSERT_SQL = """
INSERT INTO announcements (
    id, title, content, is_active, created_at, updated_at, created_by, updated_by
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?)
"""

# 首頁彈窗與公告卡片一次撈完、不分頁；公告數量不多，不需要分頁上限
ACTIVE_FETCH_LIMIT = 200


def new_id() -> str:
    return str(uuid.uuid4())


def find_row(announcement_id: str):
    return get_db().execute("SELECT * FROM announcements WHERE id = ?", (announcement_id,)).fetchone()


def get_row(announcement_id: str):
    row = find_row(announcement_id)
    if row is None:
        raise bad_request("找不到指定的公告")
    return row


def get_announcement(announcement_id: str) -> dict:
    return row_to_announcement(get_row(announcement_id))


def list_announcements(page: int, page_size: int, search: str, status: bool | None) -> dict:
    """管理清單：含停用，依建立時間新到舊排序。"""
    conditions = []
    params: list = []

    if status is not None:
        conditions.append("is_active = ?")
        params.append(1 if status else 0)

    if search:
        conditions.append("(title LIKE ? OR content LIKE ?)")
        keyword = f"%{search}%"
        params.append(keyword)
        params.append(keyword)

    where = " WHERE " + " AND ".join(conditions) if conditions else ""
    db = get_db()
    total = db.execute(f"SELECT COUNT(*) AS total FROM announcements{where}", params).fetchone()["total"]

    # 同秒建立的資料再以 id 排序，避免分頁時順序不穩定
    list_sql = f"SELECT * FROM announcements{where} ORDER BY created_at DESC, id ASC LIMIT ? OFFSET ?"
    rows = db.execute(list_sql, [*params, page_size, (page - 1) * page_size]).fetchall()

    return {
        "items": rows_to_announcements(rows),
        "total": total,
        "page": page,
        "page_size": page_size,
    }


def list_active_announcements() -> list[dict]:
    """首頁彈窗與儀表板卡片用；只回啟用中的，新到舊排序。"""
    sql = (
        "SELECT * FROM announcements WHERE is_active = 1 "
        "ORDER BY created_at DESC, id ASC LIMIT ?"
    )
    rows = get_db().execute(sql, (ACTIVE_FETCH_LIMIT,)).fetchall()
    return rows_to_announcements(rows)


def create_announcement(title: str | None, content: str, actor_id: str) -> dict:
    announcement_id = new_id()
    timestamp = now_iso()
    db = get_db()
    db.execute(
        INSERT_SQL,
        (announcement_id, title, content, 1, timestamp, timestamp, actor_id, actor_id),
    )
    db.commit()
    return get_announcement(announcement_id)


def update_announcement(announcement_id: str, title: str | None, content: str, actor_id: str) -> dict:
    get_row(announcement_id)
    db = get_db()
    sql = "UPDATE announcements SET title = ?, content = ?, updated_at = ?, updated_by = ? WHERE id = ?"
    db.execute(sql, (title, content, now_iso(), actor_id, announcement_id))
    db.commit()
    return get_announcement(announcement_id)


def set_active(announcement_id: str, is_active: bool, actor_id: str) -> dict:
    get_row(announcement_id)
    db = get_db()
    sql = "UPDATE announcements SET is_active = ?, updated_at = ?, updated_by = ? WHERE id = ?"
    db.execute(sql, (1 if is_active else 0, now_iso(), actor_id, announcement_id))
    db.commit()
    return get_announcement(announcement_id)


def delete_announcement(announcement_id: str) -> None:
    get_row(announcement_id)
    db = get_db()
    db.execute("DELETE FROM announcements WHERE id = ?", (announcement_id,))
    db.commit()


def has_dismissed_today(user_id: str) -> bool:
    row = get_db().execute(
        "SELECT dismissed_on FROM announcement_dismissals WHERE user_id = ?", (user_id,)
    ).fetchone()
    return row is not None and row["dismissed_on"] == today()


def mark_dismissed_today(user_id: str) -> None:
    """單一使用者只保留最新一次的「今日不再顯示」紀錄，換日後自然失效。"""
    db = get_db()
    db.execute(
        """
        INSERT INTO announcement_dismissals (user_id, dismissed_on, updated_at)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            dismissed_on = excluded.dismissed_on,
            updated_at = excluded.updated_at
        """,
        (user_id, today(), now_iso()),
    )
    db.commit()
