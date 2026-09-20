"""/api/dashboard/* 首頁儀表板用的彙總資料 API。"""

from flask import Blueprint

from app.auth.decorators import login_required
from app.errors.handlers import success
from app.services import auth_service, user_service

bp = Blueprint("dashboard_api", __name__, url_prefix="/api/dashboard")


@bp.get("/org-tree")
@login_required
def org_tree():
    """組織架構樹；依角色回傳不同範圍，範圍判斷交給 user_service.get_org_tree()。"""
    actor = auth_service.current_user()
    return success(user_service.get_org_tree(actor))
