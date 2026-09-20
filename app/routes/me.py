"""/api/me/* 目前登入者的個人資料。

目標一律是自己，不接受 id 參數，因此不需要 scope 檢查。
"""

from flask import Blueprint

from app.auth.decorators import login_required
from app.errors.handlers import success
from app.services import auth_service, user_service
from app.validation import json_body, required_name, required_password

bp = Blueprint("me_api", __name__, url_prefix="/api/me")


@bp.post("/update")
@login_required
def update_profile():
    actor = auth_service.current_user()
    body = json_body()
    return success(user_service.update_name(actor["id"], required_name(body), actor["id"]))


@bp.post("/password")
@login_required
def change_password():
    actor = auth_service.current_user()
    body = json_body()
    auth_service.change_password(
        actor["id"],
        required_password(body, "old_password"),
        required_password(body, "new_password"),
    )
    return success()
