#!/bin/bash
# SectorPulse 开发环境启动脚本
# Usage: bash scripts/dev.sh

set -e

echo "🚀 启动 SectorPulse 开发环境..."

# 1. 启动 PostgreSQL
echo "📦 启动 PostgreSQL..."
docker compose up -d
echo "✅ PostgreSQL 已启动 (localhost:5432)"

# 2. 等待数据库就绪
echo "⏳ 等待数据库就绪..."
sleep 3

# 3. 启动后端
echo "🐍 启动后端 (FastAPI)..."
cd backend
uvicorn app.main:app --reload --port 8000 &
BACKEND_PID=$!
cd ..

# 4. 启动前端
echo "⚛️  启动前端 (Vite)..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "✅ 开发环境已启动:"
echo "   前端: http://localhost:3000"
echo "   后端: http://localhost:8000"
echo "   API文档: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止所有服务"

# 等待子进程
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; docker compose stop" EXIT
wait
