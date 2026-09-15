"""建立資料表並確保存在一位初始 SUPER_ADMIN。可重複執行。"""

import os
import secrets
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from app.constants import ROLE_SUPER_ADMIN
from app.db import get_db, init_db
from app.services import user_service


def resolve_password() -> tuple:
    """回傳 (密碼, 是否為自動產生)；未指定時不用固定預設值，避免弱密碼上線。"""
    password = os.environ.get("INIT_SUPER_ADMIN_PASSWORD", "").strip()
    if password:
        return password, False
    return secrets.token_urlsafe(12), True


def ensure_super_admin() -> None:
    username = os.environ.get("INIT_SUPER_ADMIN_USERNAME", "superadmin")
    name = os.environ.get("INIT_SUPER_ADMIN_NAME", "超級管理員")

    # 只負責「建立」；已存在的帳號不會被覆寫密碼
    existing = get_db().execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
    if existing is not None:
        print(f"SUPER_ADMIN 已存在，略過建立：{username}")
        return

    password, generated = resolve_password()
    user = user_service.create_user(username, name, password, ROLE_SUPER_ADMIN, None)
    print(f"已建立 SUPER_ADMIN：{user['username']}")
    if generated:
        print(f"自動產生的密碼（僅顯示這一次）：{password}")
    print("請立即登入並修改密碼。")



def main() -> None:
    app = create_app()
    with app.app_context():
        init_db()
        print(f"資料庫已初始化：{app.config['DATABASE']}")
        ensure_super_admin()


if __name__ == "__main__":
    main()
