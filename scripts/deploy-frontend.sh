#!/bin/bash
# SectorPulse 前端部署到 EdgeOne Pages
# Usage: bash scripts/deploy-frontend.sh

set -e

echo "🏗️  构建前端..."
cd frontend
npm run build

echo "📦 构建完成，dist/ 已生成"
echo ""
echo "部署到 EdgeOne Pages:"
echo "  1. 登录腾讯云 EdgeOne 控制台"
echo "  2. 创建 Pages 项目，关联本仓库或手动上传 dist/"
echo "  3. 设置环境变量 VITE_API_BASE_URL 为后端地址"
echo ""
echo "或使用 EdgeOne CLI:"
echo "  npx @edgeone/cli deploy ./dist"
