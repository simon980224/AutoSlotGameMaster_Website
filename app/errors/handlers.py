"""統一的 API 錯誤型別與回應格式。

HTTP status 只使用 200 / 400 / 401 / 403 / 500（見技術文件 §7）。
"""

import logging

from flask import jsonify, request
from werkzeug.exceptions import HTTPException

from app.constants import (
    ERROR_BAD_REQUEST,
    ERROR_FORBIDDEN,
    ERROR_INTERNAL,
    ERROR_UNAUTHORIZED,
)

logger = logging.getLogger(__name__)


class ApiError(Exception):
    """所有預期內的錯誤都以這個型別拋出，由 handler 轉成統一的 JSON 回應。"""

    def __init__(self, code: str, message: str, http_status: int):
        super().__init__(message)
        self.code = code
        self.message = message
        self.http_status = http_status


def bad_request(message: str) -> ApiError:
    return ApiError(ERROR_BAD_REQUEST, message, 400)


def unauthorized(message: str = "請先登入") -> ApiError:
    return ApiError(ERROR_UNAUTHORIZED, message, 401)


def forbidden(message: str = "沒有權限執行此操作") -> ApiError:
    return ApiError(ERROR_FORBIDDEN, message, 403)


def success(data=None):
    return jsonify({"success": True, "data": data}), 200


def failure(code: str, message: str, http_status: int):
    return jsonify({"success": False, "error": {"code": code, "message": message}}), http_status


def _is_api_request() -> bool:
    """只有 /api/* 回 JSON；頁面路由維持 Flask 預設的 HTML 錯誤頁。"""
    return request.path.startswith("/api/")


def register_error_handlers(app) -> None:
    @app.errorhandler(ApiError)
    def handle_api_error(error: ApiError):
        return failure(error.code, error.message, error.http_status)

    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        # Flask 自己丟的 404/405/CSRF 等，收旛成文件 §7 定義的四種 status
        if not _is_api_request():
            return error
        if error.code == 401:
            return failure(ERROR_UNAUTHORIZED, "請先登入", 401)
        if error.code == 403:
            return failure(ERROR_FORBIDDEN, "沒有權限執行此操作", 403)
        if error.code and error.code >= 500:
            return failure(ERROR_INTERNAL, "伺服器發生未預期的錯誤", 500)
        return failure(ERROR_BAD_REQUEST, "請求無效", 400)

    @app.errorhandler(Exception)
    def handle_unexpected(error: Exception):
        # 細節只進 log，回應不得帶出 stack trace / SQL / 內部資訊
        logger.exception("unhandled error: %s", error)
        if not _is_api_request():
            raise error
        return failure(ERROR_INTERNAL, "伺服器發生未預期的錯誤", 500)
