from sqlmodel import Session, select
from passlib.context import CryptContext
from fastapi_user_auth.auth.models import User, Role, CasbinRule

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

ROLES = [
    ("co", "全廠管理"),
    ("fi", "財務會計"),
    ("mm", "物料管理"),
    ("sd", "業務銷售"),
    ("pp", "生產計劃"),
    ("wm", "倉庫管理"),
]

# root = 框架內建超級使用者 (u:root 在 Casbin matcher 中有特殊處理)
USERS = [
    ("root",  "co"),
    ("admin", "co"),
    ("co01",  "co"),
    ("fi01",  "fi"),
    ("mm01",  "mm"),
    ("sd01",  "sd"),
    ("pp01",  "pp"),
    ("wm01",  "wm"),
]


def _init_sync(session: Session) -> None:
    # 1. 角色
    for key, name in ROLES:
        if not session.scalar(select(Role).where(Role.key == key)):
            session.add(Role(key=key, name=name))
    session.flush()

    # 2. 帳號 + grouping rules
    pwd_hash = pwd_context.hash("123456")
    for username, role_key in USERS:
        if not session.scalar(select(User).where(User.username == username)):
            session.add(User(username=username, password=pwd_hash, is_active=True))
        session.flush()

        exists = session.scalar(
            select(CasbinRule).where(
                CasbinRule.ptype == "g",
                CasbinRule.v0 == f"u:{username}",
                CasbinRule.v1 == f"r:{role_key}",
            )
        )
        if not exists:
            session.add(CasbinRule(ptype="g", v0=f"u:{username}", v1=f"r:{role_key}"))

    # 3. root 超級使用者 policy（5 欄位: sub, obj, act, group, eft）
    # Casbin matcher: r.sub=="u:root" && p.eft=="allow" => 全通
    root_policy = session.scalar(
        select(CasbinRule).where(
            CasbinRule.ptype == "p",
            CasbinRule.v0 == "u:root",
            CasbinRule.v4 == "allow",
        )
    )
    if not root_policy:
        session.add(CasbinRule(
            ptype="p", v0="u:root", v1="*", v2="*", v3="page", v4="allow"
        ))

    session.flush()


async def init_auth_data(site) -> None:
    await site.db.async_run_sync(_init_sync, is_session=True)
    await site.db.async_commit()
    print("[OK] Auth data initialized.")
