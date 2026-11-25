#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$ROOT/backend"
FRONTEND_DIR="$ROOT/frontend"
LOG_DIR="${TMPDIR:-/tmp}/campus_market_demo"
mkdir -p "$LOG_DIR"
export PATH="$HOME/.local/bin:$PATH"

BACKEND_PID=""
PREVIEW_PID=""
TUNNEL_PID=""

cleanup() {
  echo
  echo "正在停止演示服务..."
  if [ -n "$TUNNEL_PID" ]; then kill "$TUNNEL_PID" 2>/dev/null || true; fi
  if [ -n "$PREVIEW_PID" ]; then kill -- -"$PREVIEW_PID" 2>/dev/null || true; fi
  if [ -n "$BACKEND_PID" ]; then kill -- -"$BACKEND_PID" 2>/dev/null || true; fi
  wait 2>/dev/null || true
}
trap cleanup EXIT INT TERM

cd "$BACKEND_DIR"
if [ ! -x .venv/bin/python ]; then
  echo "未找到 backend/.venv，请先创建虚拟环境并安装依赖。"
  exit 1
fi

echo "启动后端 (127.0.0.1:8000)..."
setsid .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 \
  >"$LOG_DIR/backend.log" 2>&1 &
BACKEND_PID=$!

for _ in $(seq 1 30); do
  if curl -sf --max-time 1 http://127.0.0.1:8000/api/v1/health >/dev/null; then
    break
  fi
  sleep 1
done
if ! curl -sf --max-time 2 http://127.0.0.1:8000/api/v1/health >/dev/null; then
  echo "后端启动失败，日志：$LOG_DIR/backend.log"
  tail -n 30 "$LOG_DIR/backend.log" || true
  exit 1
fi
echo "后端就绪：http://127.0.0.1:8000"

echo "构建前端..."
cd "$FRONTEND_DIR"
npm run build >"$LOG_DIR/frontend-build.log" 2>&1 || {
  echo "前端构建失败，日志：$LOG_DIR/frontend-build.log"
  tail -n 30 "$LOG_DIR/frontend-build.log" || true
  exit 1
}

echo "启动前端预览 (127.0.0.1:8080)..."
setsid npm run preview -- --host 127.0.0.1 --port 8080 \
  >"$LOG_DIR/frontend.log" 2>&1 &
PREVIEW_PID=$!

for _ in $(seq 1 30); do
  if curl -sf --max-time 1 http://127.0.0.1:8080/ >/dev/null; then
    break
  fi
  sleep 1
done
if ! curl -sf --max-time 2 http://127.0.0.1:8080/ >/dev/null; then
  echo "前端预览启动失败，日志：$LOG_DIR/frontend.log"
  tail -n 30 "$LOG_DIR/frontend.log" || true
  exit 1
fi
echo "本地演示地址：http://127.0.0.1:8080"

if [ "${1:-}" = "--no-tunnel" ]; then
  echo
  echo "已跳过 Cloudflare Tunnel，按 Ctrl+C 停止服务。"
  wait
  exit 0
fi

if ! command -v cloudflared >/dev/null 2>&1; then
  echo
  echo "未找到 cloudflared。可执行 scripts/install_cloudflared.sh 安装，"
  echo "或先使用 ./scripts/start_demo.sh --no-tunnel 在本机演示。"
  exit 1
fi

echo
echo "启动 Cloudflare Quick Tunnel..."
echo "提示：公网链接有效期内，任何拿到链接的人都可以访问，请演示结束后 Ctrl+C 关闭。"
echo

attempt=1
max_attempts=3
while [ "$attempt" -le "$max_attempts" ]; do
  echo "Cloudflare Tunnel 启动（第 $attempt 次）..."
  set +e
  cloudflared tunnel --url http://127.0.0.1:8080 --no-autoupdate --protocol http2 2>&1 \
    | tee "$LOG_DIR/tunnel.log"
  status=${PIPESTATUS[0]}
  set -e

  if [ "$status" -eq 0 ] || [ "$status" -eq 130 ]; then
    exit "$status"
  fi

  if grep -q "status 429" "$LOG_DIR/tunnel.log"; then
    echo
    echo "Cloudflare 限制了 Quick Tunnel 的创建频率（HTTP 429）。"
    echo "请等待 5～10 分钟后再试；如果经常遇到，建议改用 Named Tunnel。"
    break
  fi

  if grep -q "failed to request quick Tunnel" "$LOG_DIR/tunnel.log"; then
    echo
    echo "无法连接 Cloudflare API，可能是 DNS 或网络临时故障。"
    if [ "$attempt" -lt "$max_attempts" ]; then
      echo "10 秒后自动重试..."
      sleep 10
    fi
  else
    echo "隧道异常退出（退出码 $status），日志：$LOG_DIR/tunnel.log"
    break
  fi
  attempt=$((attempt + 1))
done

echo
echo "隧道启动失败。可先检查网络和 DNS："
echo "  getent hosts api.trycloudflare.com"
echo "  curl -I https://api.trycloudflare.com"
