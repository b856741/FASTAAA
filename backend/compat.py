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


def _patch_role_admin_group_concat():
    """
    fastapi-user-auth 的 RoleAdmin 使用 group_concat()（SQLite/MySQL 語法）。
    SQL Server 不支援 group_concat，須換成 STRING_AGG。
    做法：重建 CasbinSubjectRolesQuery 與 UserRoleNameLabel，
    並同步更新 admin.admin 模組內的引用，讓 RoleAdmin.get_select() 使用新版。
    """
    try:
        import fastapi_user_auth.auth.models as _auth_models
        import fastapi_user_auth.admin.admin as _admin_mod
        from sqlalchemy import func, select, literal_column
        from fastapi_amis_admin.crud.parser import LabelField
        from fastapi_amis_admin.models import Field

        if getattr(_admin_mod, '_mssql_group_concat_patched', False):
            return

        CasbinRule = _auth_models.CasbinRule
        Role       = _auth_models.Role

        # 用 STRING_AGG 重建子查詢（SQL Server 相容）
        new_subq = (
            select(
                CasbinRule.v0.label("subject"),
                func.string_agg(Role.name, literal_column("','")).label("role_names"),
                func.string_agg(Role.key,  literal_column("','")).label("role_keys"),
            )
            .where(CasbinRule.ptype == "g")
            .outerjoin(Role, CasbinRule.v1 == "r:" + Role.key)
            .group_by(CasbinRule.v0)
            .subquery()
        )

        new_label = LabelField(
            new_subq.c.role_names.label("role_names"),
            field=Field("", title="Permission role"),
        )

        # 先保留舊 label 的引用，才能在 list_display 比對
        old_label = _auth_models.UserRoleNameLabel

        # 同步更新兩個模組的模組級別引用
        _auth_models.CasbinSubjectRolesQuery = new_subq
        _auth_models.UserRoleNameLabel       = new_label
        _admin_mod.CasbinSubjectRolesQuery   = new_subq
        _admin_mod.UserRoleNameLabel         = new_label

        # 用 old_label 比對，把 RoleAdmin 的 list_display / search_fields 換成新 label
        from fastapi_user_auth.admin.admin import RoleAdmin
        RoleAdmin.list_display  = [
            new_label if x is old_label else x
            for x in RoleAdmin.list_display
        ]
        RoleAdmin.search_fields = [
            new_label if x is old_label else x
            for x in RoleAdmin.search_fields
        ]

        _admin_mod._mssql_group_concat_patched = True

    except Exception as e:
        print(f"[compat] _patch_role_admin_group_concat failed: {e}")


_patch_role_admin_group_concat()
