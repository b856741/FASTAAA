import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()

MSSQL_SERVER = os.getenv("MSSQL_SERVER", "localhost,1433")
MSSQL_DB     = os.getenv("MSSQL_DB",     "gemio")
MSSQL_USER   = os.getenv("MSSQL_USER",   "sa")
MSSQL_PWD    = os.getenv("MSSQL_PWD",    "")
SECRET_KEY   = os.getenv("SECRET_KEY",   "change-me")
PORT         = int(os.getenv("PORT",     "8090"))


def _detect_odbc_driver() -> str:
    """自動偵測已安裝的 SQL Server ODBC Driver，優先使用 18"""
    try:
        import pyodbc
        for ver in ("18", "17"):
            name = f"ODBC Driver {ver} for SQL Server"
            if name in pyodbc.drivers():
                return name.replace(" ", "+")
    except ImportError:
        pass
    return "ODBC+Driver+18+for+SQL+Server"


def get_db_url() -> str:
    """回傳 gemio BI 資料庫的非同步連線字串"""
    driver  = _detect_odbc_driver()
    pwd_enc = quote_plus(MSSQL_PWD)
    return (
        f"mssql+aioodbc://{MSSQL_USER}:{pwd_enc}"
        f"@{MSSQL_SERVER}/{MSSQL_DB}"
        f"?driver={driver}&TrustServerCertificate=yes"
    )
