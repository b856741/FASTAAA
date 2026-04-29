"""
相容性修補：必須在所有 fastapi_amis_admin 匯入前執行。
"""
import sqlmodel._compat as _sm

# 1. sqlmodel 0.0.38 移除了 post_init_field_info，補回 no-op
if not hasattr(_sm, "post_init_field_info"):
    _sm.post_init_field_info = lambda field_info: None


def _patch_auth_admin_ordering():
    """
    SQL Server 分頁查詢強制需要 ORDER BY。
    fastapi-user-auth 內建的 CasbinRuleAdmin 沒有設 ordering，
    RoleAdmin 雖有但 outerjoin 後仍會觸發錯誤。
    在類別被用於建立實例前直接修改 class 屬性。
    """
    try:
        from fastapi_user_auth.admin.admin import (
            CasbinRuleAdmin, RoleAdmin, UserAdmin, LoginHistoryAdmin
        )
        from fastapi_user_auth.auth.models import CasbinRule, Role, User

        if not getattr(CasbinRuleAdmin, '_mssql_patched', False):
            CasbinRuleAdmin.ordering = [CasbinRule.id]
            CasbinRuleAdmin._mssql_patched = True

        if not getattr(RoleAdmin, '_mssql_patched', False):
            RoleAdmin.ordering = [Role.id]
            RoleAdmin._mssql_patched = True

        if not getattr(UserAdmin, '_mssql_patched', False):
            UserAdmin.ordering = [User.id]
            UserAdmin._mssql_patched = True

        if not getattr(LoginHistoryAdmin, '_mssql_patched', False):
            from fastapi_user_auth.auth.models import LoginHistory
            LoginHistoryAdmin.ordering = [LoginHistory.id.desc()]
            LoginHistoryAdmin._mssql_patched = True

    except Exception:
        pass  # 匯入失敗時靜默略過，不影響啟動


_patch_auth_admin_ordering()
