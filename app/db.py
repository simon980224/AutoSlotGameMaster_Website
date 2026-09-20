"""SQLite 連線管理與初始化。

連線放在 flask.g，每個 request 建立一次、結束時關閉；SQLite 連線不可跨執行緒共用。
"""

import sqlite3
from pathlib import Path

from flask import current_app, g

SCHEMA_FILE = "schema.sql"


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        database = current_app.config["DATABASE"]
        if database != ":memory:":
            Path(database).parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(database)
        # 讓查詢結果可用欄位名存取（row["username"]）
        connection.row_factory = sqlite3.Row
        # SQLite 預設不檢查外鍵，每條連線都要自己打開
        connection.execute("PRAGMA foreign_keys = ON")
        g.db = connection
    return g.db


def close_db(exception=None) -> None:
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db() -> None:
    """建表並寫入 roles 種子資料；schema.sql 全部使用 IF NOT EXISTS，可重複執行。"""
    schema_path = Path(current_app.root_path) / SCHEMA_FILE
    get_db().executescript(schema_path.read_text(encoding="utf-8"))
    get_db().commit()
    _ensure_user_audit_columns()


def _ensure_user_audit_columns() -> None:
    """相容既有資料庫：CREATE TABLE IF NOT EXISTS 不會替既有的 users 表補上新欄位。"""
    db = get_db()
    existing = {row["name"] for row in db.execute("PRAGMA table_info(users)")}
    for column in ("created_by", "updated_by"):
        if column not in existing:
            db.execute(f"ALTER TABLE users ADD COLUMN {column} TEXT NULL REFERENCES users(id)")
    db.commit()


def init_app(app) -> None:
    app.teardown_appcontext(close_db)
