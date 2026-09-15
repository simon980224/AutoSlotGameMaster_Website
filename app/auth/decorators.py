"""登入與角色檢查裝飾器。

這裡只管「角色能不能呼叫這支 API」；「能不能動這筆資料」要再用 permissions.py 檢查。
"""

from functools import wraps

from app.errors.handlers import forbidden, unauthorized
from app.services import auth_service


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if auth_service.current_user() is None:
            raise unauthorized()
        return view(*args, **kwargs)

    return wrapped


def role_required(*allowed_roles):
    """參數傳 constants.py 的 role code。"""

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = auth_service.current_user()
            # 未登入回 401、登入但角色不對回 403，不可混用
            if user is None:
                raise unauthorized()
            if user["role"]["code"] not in allowed_roles:
                raise forbidden()
            return view(*args, **kwargs)

        return wrapped

    return decorator
