from typing import Optional, List
from decimal import Decimal
from fastapi import Request
from sqlmodel import SQLModel, Field
from fastapi_amis_admin.admin import admin
from fastapi_amis_admin.admin.admin import PageSchema


class ReadOnlyAdmin(admin.ModelAdmin):
    """唯讀 ModelAdmin：禁止新增、修改、刪除（View 資料表專用）"""
    async def has_create_permission(self, request: Request, data=None, **kwargs) -> bool:
        return False
    async def has_update_permission(self, request: Request, item_id: List[str] = None, data=None, **kwargs) -> bool:
        return False
    async def has_delete_permission(self, request: Request, item_id: List[str] = None, **kwargs) -> bool:
        return False
    async def get_read_form(self, request: Request):
        form = await super().get_read_form(request)
        # AMIS $variable syntax only works for ASCII names.
        # Chinese pk_name requires explicit ${...} braces so AMIS resolves the value correctly.
        form.initApi = f"get:{self.router_path}/item/${{{self.pk_name}}}"
        return form

# ── gemio view：科目餘額表 ─────────────────────────────────────
class 科目餘額(SQLModel, table=True):
    __tablename__ = "科目餘額表"

    會計科目: str = Field(primary_key=True, max_length=6)
    科目名稱: Optional[str] = Field(default=None, max_length=48)
    科目餘額: Optional[Decimal] = Field(default=None)

# ── gemio view：應收明細表 ─────────────────────────────────────
class 應收明細(SQLModel, table=True):
    __tablename__ = "應收明細表"

    收款編號: str = Field(primary_key=True, max_length=10)
    立帳日期: Optional[str] = Field(default=None, max_length=8)
    出貨編號: Optional[str] = Field(default=None, max_length=15)
    帳款月份: Optional[str] = Field(default=None, max_length=6)
    客戶代碼: Optional[str] = Field(default=None, max_length=8)
    客戶名稱: Optional[str] = Field(default=None, max_length=40)
    應收金額: Optional[Decimal] = Field(default=None)
    預收款日: Optional[str] = Field(default=None, max_length=8)
    收款金額: Optional[Decimal] = Field(default=None)
    應收餘額: Optional[Decimal] = Field(default=None)

# ── Admin ─────────────────────────────────────────────────────
class 科目餘額Admin(ReadOnlyAdmin):
    page_schema = PageSchema(label="科目餘額表", icon="fa fa-book")
    model = 科目餘額
    pk_name = "會計科目"
    ordering = [科目餘額.會計科目]

class 應收明細Admin(ReadOnlyAdmin):
    page_schema = PageSchema(label="應收明細表", icon="fa fa-file-invoice-dollar")
    model = 應收明細
    pk_name = "收款編號"
    ordering = [應收明細.收款編號]

class FIAdminGroup(admin.AdminApp):
    page_schema = PageSchema(label="財務會計 FI", icon="fa fa-balance-scale")

    def __init__(self, app):
        super().__init__(app)
        self.register_admin(科目餘額Admin)
        self.register_admin(應收明細Admin)
