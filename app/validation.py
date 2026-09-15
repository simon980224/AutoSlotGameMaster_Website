"""Request 欄位解析與驗證；所有輸入都必須經過這裡。

這裡是系統邊界：只做「格式」驗證（型別、長度、必填），
「權限」交給 auth/permissions.py，「資料一致性」交給 services/user_service.py。
驗證失敗一律 raise ApiError，由 errors/handlers.py 轉成 400 回應。
"""

from __future__ import annotations

from typing import Any

from flask import request

from app.constants import MAX_NAME_LENGTH, MAX_USERNAME_LENGTH, MIN_PASSWORD_LENGTH
from app.errors.handlers import bad_request


def json_body() -> dict[str, Any]:
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise bad_request("Request body 必須是 JSON 物件")
    return body


def required_str(body: dict[str, Any], field: str, max_length: int) -> str:
    value = body.get(field)
    if not isinstance(value, str) or not value.strip():
        raise bad_request(f"欄位 {field} 為必填字串")
    value = value.strip()
    if len(value) > max_length:
        raise bad_request(f"欄位 {field} 長度不可超過 {max_length}")
    return value


def required_bool(body: dict[str, Any], field: str) -> bool:
    value = body.get(field)
    if not isinstance(value, bool):
        raise bad_request(f"欄位 {field} 必須是 true 或 false")
    return value


def optional_str(body: dict[str, Any], field: str, max_length: int) -> str | None:
    if field not in body or body[field] is None:
        return None
    return required_str(body, field, max_length)


def required_id(body: dict[str, Any], field: str = "id") -> str:
    return required_str(body, field, 64)


def required_username(body: dict[str, Any]) -> str:
    return required_str(body, "username", MAX_USERNAME_LENGTH)


def required_name(body: dict[str, Any]) -> str:
    return required_str(body, "name", MAX_NAME_LENGTH)


def required_password(body: dict[str, Any], field: str = "password") -> str:
    value = body.get(field)
    if not isinstance(value, str) or len(value) < MIN_PASSWORD_LENGTH:
        raise bad_request(f"欄位 {field} 至少需要 {MIN_PASSWORD_LENGTH} 個字元")
    return value


def query_id(field: str = "id") -> str:
    value = request.args.get(field, "").strip()
    if not value:
        raise bad_request(f"query 參數 {field} 為必填")
    return value


def query_pagination(default_page_size: int, max_page_size: int) -> tuple[int, int]:
    """回傳 (page, page_size)；page_size 會被限制在上限內，避免一次拉完整張表。"""
    page = _positive_int(request.args.get("page"), 1, "page")
    page_size = _positive_int(request.args.get("page_size"), default_page_size, "page_size")
    if page_size > max_page_size:
        page_size = max_page_size
    return page, page_size


def query_search() -> str:
    return request.args.get("search", "").strip()


def query_optional_bool(field: str) -> bool | None:
    """選填的布林篩選；空字串代表「不篩選」，其他非法值一律拒絕。"""
    raw = request.args.get(field, "").strip().lower()
    if raw == "":
        return None
    if raw in ("true", "1"):
        return True
    if raw in ("false", "0"):
        return False
    raise bad_request(f"query 參數 {field} 必須是 true 或 false")


def _positive_int(raw: str | None, fallback: int, field: str) -> int:
    if raw is None or raw == "":
        return fallback
    try:
        value = int(raw)
    except ValueError:
        raise bad_request(f"query 參數 {field} 必須是整數")
    if value < 1:
        raise bad_request(f"query 參數 {field} 必須大於 0")
    return value
