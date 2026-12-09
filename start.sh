#!/usr/bin/env bash
# 一键启动：后端 FastAPI + 前端 Vite
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -x ".venv/bin/python" ]; then
  echo "缺少 .venv，请先执行：python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt"
  exit 1
fi

if [ ! -d "frontend/node_modules" ]; then
  echo "缺少前端依赖，请先执行：cd frontend && npm install"
  exit 1
fi

echo "后端文档：http://127.0.0.1:8000/docs"
echo "前端页面：http://127.0.0.1:5173/login"
echo "按 Ctrl+C 停止两个服务"
echo

.venv/bin/python main.py &
BACK_PID=$!

(cd frontend && npm run dev) &
FRONT_PID=$!

cleanup() {
  kill "$BACK_PID" "$FRONT_PID" 2>/dev/null || true
}
trap cleanup INT TERM EXIT

wait "$BACK_PID" "$FRONT_PID"
