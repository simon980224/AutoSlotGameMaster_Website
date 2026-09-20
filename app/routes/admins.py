"""/api/admins/* 管理員管理 API；除所屬用戶查詢外一律限 SUPER_ADMIN。"""

from flask import Blueprint, current_app

from app.auth import permissions
from app.auth.decorators import role_required
from app.constants import ROLE_ADMIN, ROLE_SUPER_ADMIN, ROLE_USER
from app.errors.handlers import forbidden, success
from app.services import auth_service, user_service
from app.validation import (
    json_body,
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

bp = Blueprint("admins_api", __name__, url_prefix="/api/admins")


def _get_admin(admin_id: str) -> dict:
    """取管理員；防止用 /api/admins/* 的端點去動到會員或超級管理員。"""
    admin = user_service.get_user(admin_id)
    if admin["role"]["code"] != ROLE_ADMIN:
        raise forbidden("指定的對象不是管理員")
    return admin


@bp.get("")
@role_required(ROLE_SUPER_ADMIN)
def list_admins():
    page, page_size = query_pagination(
        current_app.config["DEFAULT_PAGE_SIZE"], current_app.config["MAX_PAGE_SIZE"]
    )
    return success(user_service.list_users(
        [ROLE_ADMIN], page, page_size, query_search(), None, query_optional_bool("status")
    ))


@bp.get("/detail")
@role_required(ROLE_SUPER_ADMIN)
def admin_detail():
    return success(_get_admin(query_id()))


@bp.post("/create")
@role_required(ROLE_SUPER_ADMIN)
def create_admin():
    actor = auth_service.current_user()
    body = json_body()
    admin = user_service.create_user(
        required_username(body),
        required_name(body),
        required_password(body),
        ROLE_ADMIN,
        actor["id"],  # 管理員的所屬上層固定為建立他的超級管理員
        actor["id"],
    )
    return success(admin)


@bp.post("/update")
@role_required(ROLE_SUPER_ADMIN)
def update_admin():
    actor = auth_service.current_user()
    body = json_body()
    admin = _get_admin(required_id(body))
    return success(user_service.update_name(admin["id"], required_name(body), actor["id"]))


@bp.post("/status")
@role_required(ROLE_SUPER_ADMIN)
def update_admin_status():
    actor = auth_service.current_user()
    body = json_body()
    admin = _get_admin(required_id(body))
    return success(user_service.set_status(admin["id"], required_bool(body, "status"), actor["id"]))


@bp.post("/delete")
@role_required(ROLE_SUPER_ADMIN)
def delete_admin():
    actor = auth_service.current_user()
    body = json_body()
    admin = _get_admin(required_id(body))
    user_service.delete_user(admin["id"], actor["id"])
    return success()


@bp.get("/users")
@role_required(ROLE_SUPER_ADMIN, ROLE_ADMIN)
def list_managed_users():
    """查詢某位管理員的所屬會員。"""
    actor = auth_service.current_user()
    admin_id = query_id()
    # ADMIN 只能查自己的，不能帶別人的 id 偷看
    if not permissions.is_super_admin(actor) and actor["id"] != admin_id:
        raise forbidden()

    page, page_size = query_pagination(
        current_app.config["DEFAULT_PAGE_SIZE"], current_app.config["MAX_PAGE_SIZE"]
    )
    result = user_service.list_users(
        [ROLE_USER], page, page_size, query_search(), admin_id, query_optional_bool("status")
    )
    return success(result)
