"""Role + Scope 權限判斷；所有 API 都必須經過這裡。

階級高低一律以 roles.level 比較，不寫死角色之間的關係。
"""

from __future__ import annotations

from app.constants import ROLE_ADMIN, ROLE_SUPER_ADMIN
from app.errors.handlers import forbidden
from app.services import role_service


def role_code(user: dict) -> str:
    return user["role"]["code"]


def is_super_admin(actor: dict) -> bool:
    return role_code(actor) == ROLE_SUPER_ADMIN


def is_admin(actor: dict) -> bool:
    return role_code(actor) == ROLE_ADMIN


def outranks(actor: dict, target: dict) -> bool:
    """actor 的階級是否高於 target（level 數字越小越高）。"""
    return role_service.level(role_code(actor)) < role_service.level(role_code(target))


def owns(actor: dict, target: dict) -> bool:
    """target 是不是掛在 actor 底下。"""
    return target["manager_id"] == actor["id"]


def can_view_user(actor: dict, target: dict) -> bool:
    # 本人永遠可以看自己
    if actor["id"] == target["id"]:
        return True
    # 平行或低階一律不可（ADMIN 看不到另一位 ADMIN）
    if not outranks(actor, target):
        return False
    if is_super_admin(actor):
        return True
    # ADMIN 只能看自己的會員
    return is_admin(actor) and owns(actor, target)


def can_modify_user(actor: dict, target: dict) -> bool:
    # 可以看到就可以改名稱；狀態與歸屬另外把關
    return can_view_user(actor, target)


def can_change_status(actor: dict, target: dict) -> bool:
    # 與 can_view_user 的差別：不包含「本人」，不能自己停用自己
    if not outranks(actor, target):
        return False
    if is_super_admin(actor):
        return True
    return is_admin(actor) and owns(actor, target)


def assert_can_view_user(actor: dict, target: dict) -> None:
    if not can_view_user(actor, target):
        raise forbidden()


def assert_can_modify_user(actor: dict, target: dict) -> None:
    if not can_modify_user(actor, target):
        raise forbidden()


def assert_can_change_status(actor: dict, target: dict) -> None:
    if not can_change_status(actor, target):
        raise forbidden()


def scope_manager_id(actor: dict) -> str | None:
    """ADMIN 的列表查詢只能看到自己的所屬會員。"""
    if is_admin(actor):
        return actor["id"]
    return None
