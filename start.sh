#!/bin/bash

# DevOps Platform 启动脚本

cd "$(dirname "$0")"

echo "=== 启动 DevOps 平台 ==="

# 启动后端 (Django)
echo "[1/2] 启动后端服务 (http://127.0.0.1:8000)..."
cd backend
source ../venv/bin/activate
python manage.py runserver 0.0.0.0:8000 &
BACKEND_PID=$!
cd ..

# 等待后端启动
sleep 2

# 启动前端 (Vite)
echo "[2/2] 启动前端服务 (http://localhost:5173)..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "=== 服务已启动 ==="
echo "前端: http://localhost:5173"
echo "后端: http://127.0.0.1:8000"
echo ""
echo "默认登录账号: admin / admin123"
echo ""
echo "按 Ctrl+C 停止所有服务"

# 等待信号
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM
wait
