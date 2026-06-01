# SectorPulse — 板块轮动投资决策辅助系统

A股板块轮动信号雷达，政策+资金+技术三维共振，辅助长线ETF投资决策。

## 技术栈

| 层 | 技术 |
|----|------|
| 前端 | Vite + React 18 + TypeScript + MUI 6 + ECharts + TanStack Query + Zustand + Tailwind |
| 后端 | Python 3.13 + FastAPI + SQLAlchemy 2 + APScheduler |
| 数据库 | PostgreSQL 16 |
| 数据源 | NeoData API |
| AI | DeepSeek API（政策解析） |
| 推送 | 企业微信应用消息 |

## 快速启动

```bash
# 1. 启动 PostgreSQL
docker compose up -d

# 2. 初始化数据库
cd backend
cp .env.example .env  # 编辑填入你的 API Key
pip install -e .
python -m scripts.init_db

# 3. 启动后端
uvicorn app.main:app --reload --port 8000

# 4. 启动前端（新终端）
cd frontend
npm install
npm run dev
```

访问 http://localhost:3000

## 目录结构

```
├── backend/             # FastAPI 后端
│   ├── app/
│   │   ├── config.py        # 应用配置
│   │   ├── main.py          # 入口
│   │   ├── models/          # SQLAlchemy 模型
│   │   ├── schemas/         # Pydantic 序列化
│   │   ├── repositories/    # 数据访问层
│   │   ├── services/        # 业务逻辑（信号引擎/政策分析/持仓监控/推送）
│   │   └── routers/         # API 路由
│   ├── alembic/             # 数据库迁移
│   ├── scripts/             # 工具脚本
│   └── Dockerfile
├── frontend/            # React 前端
│   ├── src/
│   │   ├── api/             # API 调用层
│   │   ├── components/      # 业务组件
│   │   ├── hooks/           # 自定义 Hooks
│   │   ├── pages/           # 页面组件
│   │   ├── stores/          # Zustand 状态
│   │   ├── types/           # TypeScript 类型
│   │   └── utils/           # 工具函数
│   └── .env.production
├── deploy/              # 部署配置
├── scripts/             # 启动/部署脚本
├── docker-compose.yml   # 本地 PostgreSQL
└── docs/                # 设计文档
```

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| DATABASE_URL | PostgreSQL 连接串 | postgresql+asyncpg://postgres:postgres@localhost:5432/sectorpulse |
| NEODATA_API_KEY | NeoData 数据源 Key | — |
| DEEPSEEK_API_KEY | DeepSeek AI Key | — |
| WECHAT_CORP_ID | 企业微信 Corp ID | — |
| WECHAT_AGENT_ID | 企业微信应用 ID | — |
| WECHAT_SECRET | 企业微信 Secret | — |
| CORS_ORIGINS | 允许的前端域名（逗号分隔） | http://localhost:3000,http://localhost:5173 |

## 部署

- **后端**: 腾讯云轻量 2C4G，Docker 部署，Nginx 反代
- **前端**: 腾讯云 EdgeOne Pages，`npm run build` 后上传 dist/
- **数据库**: 同轻量服务器 Docker PostgreSQL（或云数据库）

```bash
# 后端部署
cd backend && docker build -t sectorpulse-api .
docker run -d --env-file .env -p 8000:8000 sectorpulse-api

# 前端部署
bash scripts/deploy-frontend.sh
```
