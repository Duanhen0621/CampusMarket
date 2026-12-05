#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND="$ROOT/backend"

if [ ! -f "$BACKEND/.env" ]; then
  cp "$BACKEND/.env.example" "$BACKEND/.env"
  echo "已生成 backend/.env，请先修改 DATABASE_URL 中的 MySQL 账号密码，然后重新运行本脚本。"
  exit 1
fi

if [ ! -x "$BACKEND/.venv/bin/python" ]; then
  echo "创建后端虚拟环境..."
  python3 -m venv "$BACKEND/.venv"
  "$BACKEND/.venv/bin/pip" install -r "$BACKEND/requirements.txt"
fi

echo "创建数据库并执行迁移..."
cd "$BACKEND"
.venv/bin/python ../tools/init_demo_db.py

if [ "${1:-}" = "--reset" ]; then
  echo "清空旧数据并写入新的演示数据..."
  .venv/bin/python ../tools/seed_demo.py --force
else
  echo "写入演示数据..."
  .venv/bin/python ../tools/seed_demo.py
fi

echo
echo "初始化完成。启动方式："
echo "  后端：cd backend && .venv/bin/python -m uvicorn app.main:app --reload --port 8000"
echo "  前端：cd frontend && npm install && npm run dev"
