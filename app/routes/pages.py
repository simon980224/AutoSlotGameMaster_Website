"""前端頁面路由（Jinja2）。

這一層只負責 render 樣板與擋掉未登入者；畫面資料一律由前端 JS 呼叫 `/api/*` 取得，
所以這裡不做權限範圍（scope）判斷 —— 真正的授權檢查一律在 API 端。

樣板資料夾對應左側選單結構：
    users/            母頁籤「用戶管理」
    ├─ admins/        子頁籤「管理員管理」
    ├─ members/       子頁籤「會員管理」
    └─ partials/      兩個子頁籤共用的 Jinja macro
"""

from flask import Blueprint, redirect, render_template, url_for

from app.services import auth_service

bp = Blueprint("pages", __name__)


def _require_login_page():
    """未登入就導回登入頁；已登入回傳 None，讓呼叫端繼續 render。"""
    if auth_service.current_user() is None:
        return redirect(url_for("pages.login"))
    return None


@bp.get("/login")
def login():
    # 已登入者不需要再看到登入頁
    if auth_service.current_user() is not None:
        return redirect(url_for("pages.index"))
    return render_template("login.html")


@bp.get("/")
def index():
    guard = _require_login_page()
    return guard or render_template("index.html")


@bp.get("/profile")
def profile():
    guard = _require_login_page()
    return guard or render_template("profile.html")


@bp.get("/users")
def users_list():
    """會員列表（role = USER）。"""
    guard = _require_login_page()
    return guard or render_template("users/members/list.html")


@bp.get("/users/detail")
def users_detail():
    guard = _require_login_page()
    return guard or render_template("users/members/detail.html")


@bp.get("/admins")
def admins_list():
    """管理員列表（role = ADMIN）。"""
    guard = _require_login_page()
    return guard or render_template("users/admins/list.html")


@bp.get("/admins/detail")
def admins_detail():
    guard = _require_login_page()
    return guard or render_template("users/admins/detail.html")


@bp.get("/announcements")
def announcements_list():
    """公告管理；導覽選單只讓 SUPER_ADMIN 看到入口，實際授權仍由 API 端把關。"""
    guard = _require_login_page()
    return guard or render_template("announcements/list.html")
