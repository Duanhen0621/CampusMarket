"""创建演示数据库并执行 Alembic 迁移。

用法（在 backend 虚拟环境中运行）：
    cd backend
    .venv/bin/python ../tools/init_demo_db.py
"""

import subprocess
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings


def main() -> None:
    url = make_url(settings.database_url)
    if not url.drivername.startswith("mysql"):
        print(f"当前 DATABASE_URL 不是 MySQL，跳过自动建库：{url.drivername}")
        return

    database = url.database
    if not database:
        raise SystemExit("DATABASE_URL 中没有数据库名")

    server_url = url.set(database="")
    engine = create_engine(server_url, isolation_level="AUTOCOMMIT")
    try:
        with engine.connect() as connection:
            connection.execute(
                text(
                    f"CREATE DATABASE IF NOT EXISTS `{database}` "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
            )
        print(f"数据库已就绪：{database}")
    except SQLAlchemyError as exc:
        print("创建数据库失败，请确认 MySQL 账号有建库权限，或手动创建数据库。")
        print(f"DATABASE_URL: {settings.database_url}")
        print(f"错误：{exc}")
        raise SystemExit(1) from exc

    print("执行 Alembic 迁移...")
    subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=BACKEND_DIR,
        check=True,
    )
    print("数据表创建完成。")


if __name__ == "__main__":
    main()
