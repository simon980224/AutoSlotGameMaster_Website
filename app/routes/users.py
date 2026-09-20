"""/api/users/* 會員（role = USER）管理 API。

每支端點兩道關卡：裝飾器擋角色，permissions 擋資料範圍。
"""

from flask import Blueprint, current_app

from app.auth import permissions
from app.auth.decorators import login_required, role_required
from app.constants import ROLE_ADMIN, ROLE_SUPER_ADMIN, ROLE_USER
from app.errors.handlers import success
from app.services import auth_service, user_service
from app.validation import (
    json_body,
    optional_str,
    query_id,
    query_optional_bool,
    query_pagination,
    query_search,
    required_bool,
    required_id,
    required_name,
    required_password,
    required_username,
)

bp = Blueprint("users_api", __name__, url_prefix="/api/users")


@bp.get("")
@role_required(ROLE_SUPER_ADMIN, ROLE_ADMIN)
def list_users():
    actor = auth_service.current_user()
    page, page_size = query_pagination(
        current_app.config["DEFAULT_PAGE_SIZE"], current_app.config["MAX_PAGE_SIZE"]
    )
    result = user_service.list_users(
        [ROLE_USER],
        page,
        page_size,
        query_search(),
        # ADMIN 只能看到自己的會員，SUPER_ADMIN 不限
        permissions.scope_manager_id(actor),
        query_optional_bool("status"),
    )
    return success(result)


@bp.get("/detail")
@login_required
def user_detail():
    actor = auth_service.current_user()
    target = user_service.get_user(query_id())
    permissions.assert_can_view_user(actor, target)
    return success(target)


@bp.post("/create")
@role_required(ROLE_SUPER_ADMIN, ROLE_ADMIN)
def create_user():
    actor = auth_service.current_user()
    body = json_body()
    manager_id = optional_str(body, "manager_id", 64)
    if permissions.is_admin(actor):
        manager_id = actor["id"]  # ADMIN 只能建立自己底下的用戶

    user = user_service.create_user(
        required_username(body),
        required_name(body),
        required_password(body),
        ROLE_USER,
        manager_id,
        actor["id"],
    )
    return success(user)


@bp.post("/update")
@login_required
def update_user():
    actor = auth_service.current_user()
    body = json_body()
    target = user_service.get_user(required_id(body))
    permissions.assert_can_modify_user(actor, target)
    # 只取 name；body 裡的 role / status / manager_id 一律忽略，避免提權
    return success(user_service.update_name(target["id"], required_name(body), actor["id"]))


@bp.post("/status")
@role_required(ROLE_SUPER_ADMIN, ROLE_ADMIN)
def update_status():
    actor = auth_service.current_user()
    body = json_body()
    target = user_service.get_user(required_id(body))
    permissions.assert_can_change_status(actor, target)
    return success(user_service.set_status(target["id"], required_bool(body, "status"), actor["id"]))


@bp.post("/delete")
@role_required(ROLE_SUPER_ADMIN)
def delete_user():
    actor = auth_service.current_user()
    body = json_body()
    user_service.delete_user(required_id(body), actor["id"])
    return success()


@bp.post("/assign-manager")
@role_required(ROLE_SUPER_ADMIN)
def assign_manager():
    actor = auth_service.current_user()
    body = json_body()
    user_service.assign_manager(required_id(body), required_id(body, "manager_id"), actor["id"])
    return success()
