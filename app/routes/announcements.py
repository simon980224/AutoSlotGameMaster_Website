"""/api/announcements/* 公告管理與查詢 API。

寫入類端點（create/update/status/delete）限 SUPER_ADMIN；
/active 與 /dismiss-today 給任何已登入角色使用，供首頁彈窗與儀表板卡片。
"""

from flask import Blueprint, current_app

from app.auth.decorators import login_required, role_required
from app.constants import (
    MAX_ANNOUNCEMENT_CONTENT_LENGTH,
    MAX_ANNOUNCEMENT_TITLE_LENGTH,
    ROLE_SUPER_ADMIN,
)
from app.errors.handlers import success
from app.services import announcement_service, auth_service
from app.validation import (
    json_body,
    optional_str,
    query_optional_bool,
    query_pagination,
    query_search,
    required_bool,
    required_id,
    required_str,
)

bp = Blueprint("announcements_api", __name__, url_prefix="/api/announcements")


@bp.get("")
@role_required(ROLE_SUPER_ADMIN)
def list_announcements():
    page, page_size = query_pagination(
        current_app.config["DEFAULT_PAGE_SIZE"], current_app.config["MAX_PAGE_SIZE"]
    )
    return success(announcement_service.list_announcements(
        page, page_size, query_search(), query_optional_bool("status")
    ))


@bp.get("/active")
@login_required
def active_announcements():
    """首頁彈窗與「系統公告」卡片共用；一併回傳目前使用者今天是否已關閉過。"""
    actor = auth_service.current_user()
    return success({
        "items": announcement_service.list_active_announcements(),
        "dismissed_today": announcement_service.has_dismissed_today(actor["id"]),
    })


@bp.post("/dismiss-today")
@login_required
def dismiss_today():
    actor = auth_service.current_user()
    announcement_service.mark_dismissed_today(actor["id"])
    return success()


@bp.post("/create")
@role_required(ROLE_SUPER_ADMIN)
def create_announcement():
    actor = auth_service.current_user()
    body = json_body()
    announcement = announcement_service.create_announcement(
        optional_str(body, "title", MAX_ANNOUNCEMENT_TITLE_LENGTH),
        required_str(body, "content", MAX_ANNOUNCEMENT_CONTENT_LENGTH),
        actor["id"],
    )
    return success(announcement)


@bp.post("/update")
@role_required(ROLE_SUPER_ADMIN)
def update_announcement():
    actor = auth_service.current_user()
    body = json_body()
    announcement = announcement_service.update_announcement(
        required_id(body),
        optional_str(body, "title", MAX_ANNOUNCEMENT_TITLE_LENGTH),
        required_str(body, "content", MAX_ANNOUNCEMENT_CONTENT_LENGTH),
        actor["id"],
    )
    return success(announcement)


@bp.post("/status")
@role_required(ROLE_SUPER_ADMIN)
def update_status():
    actor = auth_service.current_user()
    body = json_body()
    announcement = announcement_service.set_active(
        required_id(body), required_bool(body, "status"), actor["id"]
    )
    return success(announcement)


@bp.post("/delete")
@role_required(ROLE_SUPER_ADMIN)
def delete_announcement():
    announcement_service.delete_announcement(required_id(json_body()))
    return success()
