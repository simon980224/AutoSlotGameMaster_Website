"""/api/auth/* 認證相關 API。

登入是全系統唯一的公開端點，其餘一律需要 session。
"""

from flask import Blueprint

from app.auth.decorators import login_required
from app.errors.handlers import bad_request, success
from app.services import auth_service
from app.validation import json_body, required_username

bp = Blueprint("auth_api", __name__, url_prefix="/api/auth")


@bp.post("/login")
def login():
    body = json_body()
    username = required_username(body)
    # 密碼不套長度規則：舊帳號的密碼可能不符合現行設定，交給 hash 比對判斷
    password = body.get("password")
    if not isinstance(password, str) or not password:
        raise bad_request("欄位 password 為必填")

    user = auth_service.login(username, password)
    return success({"user": user})


@bp.post("/logout")
@login_required
def logout():
    auth_service.logout()
    return success()


@bp.get("/me")
@login_required
def me():
    return success(auth_service.current_user())
