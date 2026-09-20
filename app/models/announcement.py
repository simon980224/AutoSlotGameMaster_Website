"""Announcement 資料表與 API 契約之間的轉換。

DB 的 is_active 是 INTEGER 0/1，對外一律是 bool。
"""

from __future__ import annotations

import sqlite3
from typing import Any


def row_to_announcement(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return {
        "id": row["id"],
        "title": row["title"],
        "content": row["content"],
        "is_active": bool(row["is_active"]),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "created_by": row["created_by"],
        "updated_by": row["updated_by"],
    }


def rows_to_announcements(rows) -> list[dict[str, Any]]:
    return [row_to_announcement(row) for row in rows]
