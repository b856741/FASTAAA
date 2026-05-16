from typing import Optional, List
from decimal import Decimal
from fastapi import Request
from sqlmodel import SQLModel, Field
from fastapi_amis_admin.admin import admin
from fastapi_amis_admin.admin.admin import PageSchema
from apps.fi.admin import ReadOnlyAdmin

# ── gemio view：採購明細表 ─────────────────────────────────────
class 採購明細(SQLModel, table=True):
    __tablename__ = "採購明細表"

    採購編號: str = Field(primary_key=True, max_length=10)
    項次:     str = Field(primary_key=True, max_length=4)
    採購日期: Optional[str] = Field(default=None, max_length=8)
    預定交期: Optional[str] = Field(default=None, max_length=8)
    產品編號: Optional[str] = Field(default=None, max_length=20)
    產品名稱: Optional[str] = Field(default=None, max_length=96)
    採購量: Optional[Decimal] = Field(default=None)
    進貨量: Optional[Decimal] = Field(default=None)
    結案量: Optional[Decimal] = Field(default=None)
    未交量: Optional[Decimal] = Field(default=None)

# ── gemio view：進貨明細表 ─────────────────────────────────────
class 進貨明細(SQLModel, table=True):
    __tablename__ = "進貨明細表"

    採購編號: str = Field(primary_key=True, max_length=10)
    項次:     str = Field(primary_key=True, max_length=4)
    採購日期: Optional[str] = Field(default=None, max_length=8)
    廠商編號: Optional[str] = Field(default=None, max_length=8)
    廠商名稱: Optional[str] = Field(default=None, max_length=30)
    產品編號: Optional[str] = Field(default=None, max_length=20)
    產品名稱: Optional[str] = Field(default=None, max_length=96)
    數量: Optional[Decimal] = Field(default=None)
    單價: Optional[Decimal] = Field(default=None)
    金額: Optional[Decimal] = Field(default=None)

# ── Admin ─────────────────────────────────────────────────────
class 採購明細Admin(ReadOnlyAdmin):
    page_schema = PageSchema(label="採購明細表", icon="fa fa-shopping-cart")
    model = 採購明細
    pk_name = "採購編號"
    ordering = [採購明細.採購編號]
    async def has_read_permission(self, request: Request, item_id: List[str] = None, **kwargs) -> bool:
        return False  # 複合PK，停用 detail view

class 進貨明細Admin(ReadOnlyAdmin):
    page_schema = PageSchema(label="進貨明細表", icon="fa fa-truck")
    model = 進貨明細
    pk_name = "採購編號"
    ordering = [進貨明細.採購編號]
    async def has_read_permission(self, request: Request, item_id: List[str] = None, **kwargs) -> bool:
        return False  # 複合PK，停用 detail view

class MMAdminGroup(admin.AdminApp):
    page_schema = PageSchema(label="物料管理 MM", icon="fa fa-cubes")

    def __init__(self, app):
        super().__init__(app)
        self.register_admin(採購明細Admin)
        self.register_admin(進貨明細Admin)
