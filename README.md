# GemioERP™

企業資源規劃後台系統，以 FastAPI + SQL Server + fastapi-amis-admin 建構，整合角色權限管理與多模組 ERP 架構。

## 技術棧

| 層次 | 技術 |
|------|------|
| Web 框架 | FastAPI 0.115.x |
| 後台 UI | fastapi-amis-admin 0.7.3 |
| 認證權限 | fastapi-user-auth 0.7.3 + Casbin |
| 資料庫 | SQL Server (aioodbc 非同步連線) |
| ORM | SQLModel 0.0.38 |

## 功能模組

- **FI 財務會計**：科目餘額表、應收明細表（唯讀 View）
- **MM 物料管理**：採購明細表、進貨明細表（唯讀 View）
- **BI 商業智能**：嵌入式 Dashboard（即將推出）
- **AI 人工智慧**：AI 預測與自動化工作流（即將推出）
- **用戶授權**：角色 / 使用者 / CasbinRule 管理

## 快速開始

```bash
cd backend
cp .env.example .env        # 填入實際資料庫連線資訊
pip install -r requirements.txt
python main.py
```

預設開啟於 `http://localhost:8090/admin`

## 環境變數

參考 `backend/.env.example`：

```
MSSQL_SERVER=localhost,1433
MSSQL_DB=gemio
MSSQL_USER=your_db_user
MSSQL_PWD=your_db_password
SECRET_KEY=change-this-to-a-random-secret
PORT=8090
```

## 相容性說明

`backend/compat.py` 包含兩項必要修補：
1. sqlmodel 0.0.38 移除的 `post_init_field_info` shim
2. SQL Server 分頁查詢須 ORDER BY 的 monkey-patch（針對 fastapi-user-auth 內建 Admin）
