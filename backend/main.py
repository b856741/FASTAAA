import compat  # 必須最先：修補 sqlmodel._compat 相容性

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi_amis_admin.admin.settings import Settings
from fastapi_user_auth.admin.site import AuthAdminSite
from sqlmodel import SQLModel

from core.settings import PORT, get_db_url
from core.init_auth import init_auth_data

# ── 建立 AdminSite ─────────────────────────────────────────────
site = AuthAdminSite(
    settings=Settings(
        database_url_async=get_db_url(),
        site_title="GemioERP™",
        site_icon="https://amis.baidu.com/static/favicon_v2.66ef92.png",
        language="zh_CN",
    )
)
# ── 註冊功能模組 ───────────────────────────────────────────────
from apps.fi.admin import FIAdminGroup
from apps.mm.admin import MMAdminGroup
from apps.bi.admin import BIAdmin
from apps.ai.admin import AIAdmin

site.register_admin(FIAdminGroup)
site.register_admin(MMAdminGroup)
site.register_admin(BIAdmin)
site.register_admin(AIAdmin)

# SQL Server 不支援 nvarchar(max) 欄位建立索引，移除 auth_user.email 的索引
_auth_user_tbl = SQLModel.metadata.tables.get("auth_user")
if _auth_user_tbl is not None:
    _bad_idx = {i for i in _auth_user_tbl.indexes if any(c.name == "email" for c in i.columns)}
    _auth_user_tbl.indexes -= _bad_idx

# ── lifespan ───────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    await site.db.async_run_sync(SQLModel.metadata.create_all, is_session=False)
    await init_auth_data(site)
    # AsyncEnforcer 初始化時 load_policy 未被 await，須手動載入
    await site.auth.enforcer.load_policy()
    yield

# ── FastAPI App ────────────────────────────────────────────────
app = FastAPI(
    title="GemioERP™",
    description="Powered by CoreLink AI | Featuring Embedded BI",
    version="1.0.0",
    lifespan=lifespan,
)

# 明確指定 debug 模式
site.settings.debug = True
site.mount_app(app)

@app.get("/")
async def root():
    # 嘗試不帶斜槓的跳轉，讓框架自行處理 index
    return RedirectResponse(url=site.router_path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=PORT)
