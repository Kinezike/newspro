# SectorPulse 系统架构设计文档

> 板块轮动投资决策辅助网站 — 系统架构设计 + 任务分解

---

## 1. 实现方案 + 框架选型

### 1.1 核心技术挑战

| 挑战 | 解决方案 |
|------|----------|
| 多频率数据拉取（30s/5min/30min） | APScheduler 定时调度 + asyncio 并发拉取 |
| 三层信号实时计算 | 增量计算引擎 + PostgreSQL 物化视图缓存 |
| LLM 政策解析稳定性 | 结构化 Prompt + JSON Schema 约束 + 重试机制 |
| 前端大量数据可视化 | ECharts + 虚拟列表 + 增量数据更新 |
| 单机资源限制（2C4G） | 数据分层缓存（内存→Redis→PostgreSQL）+ 限流 |

### 1.2 后端技术栈

| 库 | 版本 | 用途 |
|----|------|------|
| Python | 3.13 | 运行时 |
| fastapi | ^0.115.0 | Web 框架 |
| uvicorn | ^0.32.0 | ASGI 服务器 |
| sqlalchemy | ^2.0.36 | ORM |
| alembic | ^1.14.0 | 数据库迁移 |
| asyncpg | ^0.30.0 | PostgreSQL 异步驱动 |
| apscheduler | ^3.10.4 | 定时任务调度 |
| httpx | ^0.28.0 | 异步 HTTP 客户端（NeoData/DeepSeek） |
| pydantic | ^2.10.0 | 数据校验 |
| pandas | ^2.2.0 | 数据分析计算 |
| numpy | ^2.1.0 | 数值计算 |
| redis | ^5.2.0 | 缓存层（可选，初期用内存缓存） |
| loguru | ^0.7.3 | 日志 |

### 1.3 前端技术栈

| 库 | 版本 | 用途 |
|----|------|------|
| vite | ^6.0.0 | 构建工具 |
| react | ^18.3.0 | UI 框架 |
| typescript | ^5.6.0 | 类型安全 |
| @mui/material | ^6.2.0 | 组件库 |
| @emotion/react | ^11.13.0 | CSS-in-JS |
| echarts | ^5.5.0 | 数据可视化 |
| echarts-for-react | ^3.0.2 | ECharts React 封装 |
| react-router-dom | ^7.0.0 | 路由 |
| @tanstack/react-query | ^5.62.0 | 数据请求管理 |
| axios | ^1.7.0 | HTTP 客户端 |
| zustand | ^5.0.0 | 轻量状态管理 |
| dayjs | ^1.11.0 | 日期处理 |
| tailwindcss | ^3.4.0 | 原子化 CSS |

### 1.4 架构模式

- **后端**：分层架构（Router → Service → Repository → Model）
- **前端**：Feature-based 结构（按业务模块组织组件）
- **通信**：RESTful API + SSE（实时推送可选）
- **数据流**：Scheduler → DataFetcher → SignalEngine → Cache → API → Frontend

---

## 2. 文件列表

### 2.1 后端文件 (`backend/`)

```
backend/
├── pyproject.toml                    # 项目依赖声明
├── alembic.ini                       # 数据库迁移配置
├── alembic/
│   ├── env.py                        # Alembic 环境配置
│   └── versions/                     # 迁移版本文件
│       └── 001_initial.py
├── app/
│   ├── __init__.py
│   ├── main.py                       # FastAPI 应用入口
│   ├── config.py                     # 配置管理（环境变量）
│   ├── database.py                   # 数据库连接与会话管理
│   ├── dependencies.py               # FastAPI 依赖注入
│   ├── models/                       # SQLAlchemy ORM 模型
│   │   ├── __init__.py
│   │   ├── sector.py                 # 板块数据模型
│   │   ├── signal.py                 # 信号数据模型
│   │   ├── policy.py                 # 政策数据模型
│   │   ├── position.py               # 持仓数据模型
│   │   └── config.py                 # 配置数据模型
│   ├── schemas/                      # Pydantic 请求/响应 Schema
│   │   ├── __init__.py
│   │   ├── sector.py
│   │   ├── signal.py
│   │   ├── policy.py
│   │   ├── position.py
│   │   └── common.py                 # 通用响应格式
│   ├── routers/                      # API 路由
│   │   ├── __init__.py
│   │   ├── radar.py                  # 轮动雷达 API
│   │   ├── sector.py                 # 板块深挖 API
│   │   ├── position.py               # 持仓监控 API
│   │   └── settings.py               # 设置 API
│   ├── services/                     # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── data_fetcher.py           # NeoData 数据拉取服务
│   │   ├── signal_engine.py          # 三层信号计算引擎
│   │   ├── policy_analyzer.py        # LLM 政策解析服务
│   │   ├── push_service.py           # 企业微信推送服务
│   │   ├── position_monitor.py       # 持仓监控服务
│   │   └── cache_service.py          # 缓存管理服务
│   ├── repositories/                 # 数据访问层
│   │   ├── __init__.py
│   │   ├── sector_repo.py
│   │   ├── signal_repo.py
│   │   ├── policy_repo.py
│   │   └── position_repo.py
│   ├── scheduler/                    # 定时任务
│   │   ├── __init__.py
│   │   ├── scheduler.py              # 调度器配置
│   │   └── jobs.py                   # 任务定义
│   └── utils/                        # 工具函数
│       ├── __init__.py
│       ├── neodata_client.py         # NeoData API 客户端
│       ├── deepseek_client.py        # DeepSeek API 客户端
│       └── wechat_client.py          # 企业微信 API 客户端
```

### 2.2 前端文件 (`frontend/`)

```
frontend/
├── package.json
├── vite.config.ts
├── tsconfig.json
├── tsconfig.node.json
├── tailwind.config.ts
├── postcss.config.js
├── index.html
├── public/
│   └── favicon.svg
├── src/
│   ├── main.tsx                      # 应用入口
│   ├── App.tsx                       # 根组件 + 路由
│   ├── vite-env.d.ts
│   ├── index.css                     # 全局样式 + Tailwind
│   ├── api/                          # API 请求层
│   │   ├── client.ts                 # Axios 实例配置
│   │   ├── radar.ts                  # 轮动雷达 API
│   │   ├── sector.ts                 # 板块深挖 API
│   │   ├── position.ts               # 持仓监控 API
│   │   └── settings.ts               # 设置 API
│   ├── stores/                       # Zustand 状态管理
│   │   ├── useRadarStore.ts
│   │   ├── usePositionStore.ts
│   │   └── useSettingsStore.ts
│   ├── types/                        # TypeScript 类型定义
│   │   ├── radar.ts
│   │   ├── sector.ts
│   │   ├── position.ts
│   │   └── common.ts
│   ├── hooks/                        # 自定义 Hooks
│   │   ├── useRadarData.ts
│   │   ├── useSectorDetail.ts
│   │   └── usePositionMonitor.ts
│   ├── pages/                        # 页面组件
│   │   ├── RadarPage.tsx             # 轮动雷达页
│   │   ├── SectorPage.tsx            # 板块深挖页
│   │   ├── PositionPage.tsx          # 持仓监控页
│   │   └── SettingsPage.tsx          # 设置页
│   ├── components/                   # 业务组件
│   │   ├── layout/
│   │   │   ├── AppLayout.tsx         # 应用布局（侧边栏+内容区）
│   │   │   └── Sidebar.tsx           # 侧边导航栏
│   │   ├── radar/
│   │   │   ├── SectorRankTable.tsx   # 板块排行表
│   │   │   ├── HeatMap.tsx           # 板块热力图
│   │   │   ├── PolicyFeed.tsx        # 政策信号流
│   │   │   ├── EtfLeading.tsx        # ETF 先行指标
│   │   │   └── RotationTop10.tsx     # 轮动强度 Top10
│   │   ├── sector/
│   │   │   ├── LeaderStock.tsx       # 龙头股展示
│   │   │   ├── ValuationGauge.tsx    # 估值分位仪表
│   │   │   ├── FundFlow.tsx          # 资金集中度图
│   │   │   ├── EtfTrend.tsx          # ETF 走势图
│   │   │   ├── PolicyTimeline.tsx    # 政策时间线
│   │   │   └── StockCompare.tsx      # 个股对比
│   │   ├── position/
│   │   │   ├── WatchList.tsx         # 自选列表
│   │   │   ├── ExitSignalPanel.tsx   # 出场信号面板
│   │   │   └── EventCalendar.tsx     # 事件日历
│   │   └── common/
│   │       ├── LoadingSpinner.tsx    # 加载状态
│   │       ├── ErrorBoundary.tsx     # 错误边界
│   │       └── EmptyState.tsx        # 空状态
│   └── utils/
│       ├── format.ts                 # 格式化工具
│       └── constants.ts              # 常量定义
```

---

## 3. 数据结构和接口

### 3.1 数据库表设计（ER 关系）

```mermaid
classDiagram
    class Sector {
        +int id
        +str sector_code
        +str sector_name
        +str sector_type
        +float latest_price
        +float change_pct
        +float volume
        +float turnover
        +datetime updated_at
        +datetime created_at
    }

    class SectorDaily {
        +int id
        +int sector_id
        +date trade_date
        +float open_price
        +float close_price
        +float high_price
        +float low_price
        +float volume
        +float turnover
        +float change_pct
        +float ma5
        +float ma10
        +float ma20
        +float macd
        +float macd_signal
        +float macd_hist
    }

    class FundFlow {
        +int id
        +int sector_id
        +date trade_date
        +float net_inflow
        +float main_inflow
        +float north_inflow
        +float margin_balance
        +float etf_share_change
        +int consecutive_inflow_days
    }

    class Policy {
        +int id
        +str title
        +str source
        +str content_summary
        +datetime publish_time
        +int impact_level
        +str validity_period
        +str raw_content
        +datetime analyzed_at
    }

    class PolicySectorMapping {
        +int id
        +int policy_id
        +int sector_id
        +int benefit_score
        +str reasoning
    }

    class Signal {
        +int id
        +int sector_id
        +date trade_date
        +float policy_score
        +float fund_score
        +float tech_score
        +float composite_score
        +str signal_type
        +bool is_resonance
        +datetime calculated_at
    }

    class Position {
        +int id
        +str etf_code
        +str etf_name
        +int sector_id
        +float entry_price
        +date entry_date
        +float highest_price
        +float current_price
        +str status
        +str exit_reason
        +date exit_date
    }

    class ExitSignal {
        +int id
        +int position_id
        +str signal_type
        +str description
        +float trigger_value
        +bool is_triggered
        +datetime triggered_at
    }

    class AppConfig {
        +int id
        +str config_key
        +str config_value
        +str config_type
        +str description
        +datetime updated_at
    }

    Sector "1" --> "*" SectorDaily : has_daily_data
    Sector "1" --> "*" FundFlow : has_fund_flow
    Sector "1" --> "*" Signal : has_signals
    Sector "1" --> "*" Position : tracked_by
    Policy "1" --> "*" PolicySectorMapping : maps_to
    Sector "1" --> "*" PolicySectorMapping : mapped_from
    Position "1" --> "*" ExitSignal : has_exit_signals
```

### 3.2 后端服务类图

```mermaid
classDiagram
    class DataFetcherService {
        -httpx.AsyncClient client
        -NeoDataClient neodata
        -CacheService cache
        +fetch_sector_realtime() List~SectorQuote~
        +fetch_fund_flow(sector_code) FundFlowData
        +fetch_etf_data(etf_code) EtfData
        +fetch_north_flow() NorthFlowData
        +backfill_history(years: int) None
    }

    class SignalEngine {
        -float policy_weight
        -float fund_weight
        -float tech_weight
        -SectorRepo sector_repo
        -SignalRepo signal_repo
        +calculate_policy_score(sector_id) float
        +calculate_fund_score(sector_id) float
        +calculate_tech_score(sector_id) float
        +calculate_composite(sector_id) Signal
        +detect_resonance(sector_id) bool
        +get_rotation_ranking() List~Signal~
    }

    class PolicyAnalyzer {
        -DeepSeekClient llm
        -PolicyRepo policy_repo
        +analyze_policy(raw_text) PolicyAnalysis
        +extract_benefited_sectors(policy) List~SectorMapping~
        +score_impact(policy, sector) int
        +batch_analyze(policies) List~PolicyAnalysis~
    }

    class PositionMonitor {
        -PositionRepo position_repo
        -SignalEngine signal_engine
        +check_take_profit(position) ExitSignal?
        +check_stop_loss(position) ExitSignal?
        +check_signal_reversal(position) ExitSignal?
        +check_time_stop(position) ExitSignal?
        +run_all_checks() List~ExitSignal~
    }

    class PushService {
        -WeChatClient wechat
        -AppConfig config
        +push_new_policy(policy, sectors) None
        +push_resonance_signal(signal) None
        +push_exit_signal(exit_signal) None
        +push_daily_summary() None
    }

    class CacheService {
        -dict memory_cache
        -int ttl_seconds
        +get(key) Any?
        +set(key, value, ttl) None
        +invalidate(pattern) None
    }

    class NeoDataClient {
        -str base_url
        -str api_key
        -httpx.AsyncClient client
        +get_sector_list() List~dict~
        +get_sector_quote(code) dict
        +get_fund_flow(code, days) List~dict~
        +get_etf_info(code) dict
        +get_north_flow(date) dict
        +get_news(keywords) List~dict~
    }

    class DeepSeekClient {
        -str api_key
        -str model
        -httpx.AsyncClient client
        +chat_completion(messages, schema) dict
        +analyze_policy_text(text) PolicyResult
    }

    class WeChatClient {
        -str corp_id
        -str agent_id
        -str secret
        -str access_token
        +send_text(user, content) bool
        +send_markdown(user, content) bool
        +refresh_token() None
    }

    DataFetcherService --> NeoDataClient
    DataFetcherService --> CacheService
    SignalEngine --> CacheService
    PolicyAnalyzer --> DeepSeekClient
    PushService --> WeChatClient
    PositionMonitor --> SignalEngine
```

### 3.3 API 端点设计

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | `/api/v1/radar/ranking` | 获取板块轮动排行（含综合评分） |
| GET | `/api/v1/radar/heatmap` | 获取板块热力图数据 |
| GET | `/api/v1/radar/policies` | 获取最新政策信号流 |
| GET | `/api/v1/radar/etf-leading` | 获取 ETF 先行指标 |
| GET | `/api/v1/radar/top10` | 获取轮动强度 Top10 |
| GET | `/api/v1/sectors` | 获取板块列表 |
| GET | `/api/v1/sectors/{code}` | 获取板块详情（龙头+估值+资金） |
| GET | `/api/v1/sectors/{code}/fund-flow` | 获取板块资金流向历史 |
| GET | `/api/v1/sectors/{code}/etf` | 获取板块关联 ETF 走势 |
| GET | `/api/v1/sectors/{code}/policies` | 获取板块政策时间线 |
| GET | `/api/v1/sectors/{code}/stocks` | 获取板块成分股对比 |
| GET | `/api/v1/positions` | 获取持仓列表 |
| POST | `/api/v1/positions` | 新增持仓 |
| DELETE | `/api/v1/positions/{id}` | 删除持仓 |
| GET | `/api/v1/positions/exit-signals` | 获取所有出场信号 |
| GET | `/api/v1/positions/calendar` | 获取事件日历 |
| GET | `/api/v1/settings` | 获取用户配置 |
| PUT | `/api/v1/settings` | 更新用户配置 |
| POST | `/api/v1/settings/test-push` | 测试推送 |

---

## 4. 程序调用流程

### 4.1 数据拉取 → 信号计算 → 推送完整链路

```mermaid
sequenceDiagram
    participant Scheduler as APScheduler
    participant Fetcher as DataFetcherService
    participant NeoData as NeoData API
    participant DB as PostgreSQL
    participant Engine as SignalEngine
    participant Policy as PolicyAnalyzer
    participant DeepSeek as DeepSeek API
    participant Monitor as PositionMonitor
    participant Push as PushService
    participant WeChat as 企业微信

    Note over Scheduler: === 行情数据（每30秒） ===
    Scheduler->>Fetcher: trigger_realtime_fetch()
    Fetcher->>NeoData: get_sector_quotes()
    NeoData-->>Fetcher: sector_realtime_data
    Fetcher->>DB: upsert_sector_realtime()
    Fetcher->>Engine: notify_data_updated("realtime")

    Note over Scheduler: === 资金数据（每5分钟） ===
    Scheduler->>Fetcher: trigger_fund_flow_fetch()
    Fetcher->>NeoData: get_fund_flow(all_sectors)
    NeoData-->>Fetcher: fund_flow_data
    Fetcher->>DB: insert_fund_flow()
    Fetcher->>Engine: notify_data_updated("fund_flow")

    Note over Scheduler: === 政策数据（每30分钟） ===
    Scheduler->>Fetcher: trigger_policy_fetch()
    Fetcher->>NeoData: get_latest_news()
    NeoData-->>Fetcher: news_list
    Fetcher->>Policy: analyze_new_policies(news_list)
    Policy->>DeepSeek: chat_completion(policy_prompt)
    DeepSeek-->>Policy: {sectors, impact, validity}
    Policy->>DB: save_policy_and_mapping()
    Policy-->>Push: new_policy_event(policy, sectors)
    Push->>WeChat: send_markdown(policy_alert)

    Note over Engine: === 信号计算（资金更新后触发） ===
    Engine->>DB: get_latest_fund_flow(sector)
    Engine->>Engine: calculate_fund_score()
    Engine->>DB: get_sector_daily(sector, 20d)
    Engine->>Engine: calculate_tech_score()
    Engine->>DB: get_policy_mappings(sector)
    Engine->>Engine: calculate_policy_score()
    Engine->>Engine: composite = policy*0.3 + fund*0.4 + tech*0.3
    Engine->>Engine: detect_resonance()
    Engine->>DB: save_signal()

    alt 三层共振触发
        Engine-->>Push: resonance_signal_event(signal)
        Push->>WeChat: send_markdown(resonance_alert)
    end

    Note over Monitor: === 持仓监控（每5分钟） ===
    Scheduler->>Monitor: run_all_checks()
    Monitor->>DB: get_active_positions()
    loop 每个持仓
        Monitor->>Monitor: check_take_profit(position)
        Monitor->>Monitor: check_stop_loss(position)
        Monitor->>Monitor: check_signal_reversal(position)
        Monitor->>Monitor: check_time_stop(position)
    end
    alt 触发出场信号
        Monitor->>DB: save_exit_signal()
        Monitor-->>Push: exit_signal_event(signal)
        Push->>WeChat: send_markdown(exit_alert)
    end
```

### 4.2 前端页面数据加载流程

```mermaid
sequenceDiagram
    participant User as 用户
    participant Page as RadarPage
    participant Hook as useRadarData
    participant Query as ReactQuery
    participant API as Backend API
    participant Cache as QueryCache

    User->>Page: 访问轮动雷达页
    Page->>Hook: useRadarData()
    Hook->>Query: useQueries([ranking, heatmap, policies, top10])

    par 并行请求
        Query->>API: GET /api/v1/radar/ranking
        Query->>API: GET /api/v1/radar/heatmap
        Query->>API: GET /api/v1/radar/policies
        Query->>API: GET /api/v1/radar/top10
    end

    API-->>Query: ranking_data
    API-->>Query: heatmap_data
    API-->>Query: policies_data
    API-->>Query: top10_data

    Query->>Cache: cache_results(staleTime: 30s)
    Query-->>Hook: { ranking, heatmap, policies, top10, isLoading }
    Hook-->>Page: render_data
    Page-->>User: 展示完整 Dashboard

    Note over Query: 30秒后自动 refetch（与后端行情同步）
    Query->>API: GET /api/v1/radar/ranking (background refetch)
    API-->>Query: updated_data
    Query-->>Page: re-render (diff update)
```

---

## 5. 任务列表（按依赖顺序）

### T01: 项目基础设施

**优先级**: P0  
**依赖**: 无  
**描述**: 搭建前后端项目骨架，配置所有构建工具、依赖声明、数据库连接。

**文件清单**:
```
backend/pyproject.toml
backend/alembic.ini
backend/alembic/env.py
backend/alembic/versions/001_initial.py
backend/app/__init__.py
backend/app/main.py
backend/app/config.py
backend/app/database.py
backend/app/dependencies.py
frontend/package.json
frontend/vite.config.ts
frontend/tsconfig.json
frontend/tsconfig.node.json
frontend/tailwind.config.ts
frontend/postcss.config.js
frontend/index.html
frontend/public/favicon.svg
frontend/src/main.tsx
frontend/src/App.tsx
frontend/src/vite-env.d.ts
frontend/src/index.css
frontend/src/api/client.ts
frontend/src/types/common.ts
frontend/src/utils/constants.ts
frontend/src/utils/format.ts
frontend/src/components/common/LoadingSpinner.tsx
frontend/src/components/common/ErrorBoundary.tsx
frontend/src/components/common/EmptyState.tsx
frontend/src/components/layout/AppLayout.tsx
frontend/src/components/layout/Sidebar.tsx
```

**验收标准**:
- `backend`: uvicorn 启动成功，`/docs` 能访问 Swagger UI
- `frontend`: `npm run dev` 启动成功，显示带侧边栏的空壳布局
- 数据库迁移能正常执行创建所有表

---

### T02: 数据层 — 模型 + 数据拉取 + 缓存

**优先级**: P0  
**依赖**: T01  
**描述**: 实现所有 ORM 模型、数据仓库层、NeoData/DeepSeek/WeChat 外部客户端、定时调度器、缓存服务。

**文件清单**:
```
backend/app/models/__init__.py
backend/app/models/sector.py
backend/app/models/signal.py
backend/app/models/policy.py
backend/app/models/position.py
backend/app/models/config.py
backend/app/schemas/__init__.py
backend/app/schemas/common.py
backend/app/schemas/sector.py
backend/app/schemas/signal.py
backend/app/schemas/policy.py
backend/app/schemas/position.py
backend/app/repositories/__init__.py
backend/app/repositories/sector_repo.py
backend/app/repositories/signal_repo.py
backend/app/repositories/policy_repo.py
backend/app/repositories/position_repo.py
backend/app/utils/__init__.py
backend/app/utils/neodata_client.py
backend/app/utils/deepseek_client.py
backend/app/utils/wechat_client.py
backend/app/services/__init__.py
backend/app/services/cache_service.py
backend/app/services/data_fetcher.py
backend/app/scheduler/__init__.py
backend/app/scheduler/scheduler.py
backend/app/scheduler/jobs.py
```

**验收标准**:
- 所有 ORM 模型与数据库表对应
- NeoData 客户端能成功拉取板块列表和行情数据
- 定时调度器按配置频率触发任务
- 缓存服务正常工作（内存缓存 + TTL 过期）

---

### T03: 核心引擎 — 信号计算 + 政策解析 + 持仓监控 + 推送

**优先级**: P0  
**依赖**: T02  
**描述**: 实现三层信号计算引擎、LLM 政策解析服务、持仓出场监控、企业微信推送、以及所有后端 API 路由。

**文件清单**:
```
backend/app/services/signal_engine.py
backend/app/services/policy_analyzer.py
backend/app/services/position_monitor.py
backend/app/services/push_service.py
backend/app/routers/__init__.py
backend/app/routers/radar.py
backend/app/routers/sector.py
backend/app/routers/position.py
backend/app/routers/settings.py
```

**验收标准**:
- 信号引擎能对每个板块输出综合评分（0-100）
- 政策解析能通过 DeepSeek 提取受益板块列表
- 持仓监控能检测4种出场条件
- 推送服务能发送企业微信消息
- 所有 API 端点返回正确数据格式

---

### T04: 前端核心页面 — 轮动雷达 + 板块深挖

**优先级**: P0  
**依赖**: T01  
**描述**: 实现前端数据层（API/Store/Hook）+ 轮动雷达页全部组件 + 板块深挖页全部组件。

**文件清单**:
```
frontend/src/types/radar.ts
frontend/src/types/sector.ts
frontend/src/api/radar.ts
frontend/src/api/sector.ts
frontend/src/stores/useRadarStore.ts
frontend/src/hooks/useRadarData.ts
frontend/src/hooks/useSectorDetail.ts
frontend/src/pages/RadarPage.tsx
frontend/src/pages/SectorPage.tsx
frontend/src/components/radar/SectorRankTable.tsx
frontend/src/components/radar/HeatMap.tsx
frontend/src/components/radar/PolicyFeed.tsx
frontend/src/components/radar/EtfLeading.tsx
frontend/src/components/radar/RotationTop10.tsx
frontend/src/components/sector/LeaderStock.tsx
frontend/src/components/sector/ValuationGauge.tsx
frontend/src/components/sector/FundFlow.tsx
frontend/src/components/sector/EtfTrend.tsx
frontend/src/components/sector/PolicyTimeline.tsx
frontend/src/components/sector/StockCompare.tsx
```

**验收标准**:
- 轮动雷达页完整显示5个组件区域
- 板块深挖页能展示板块详细信息
- 数据从后端 API 正确获取并渲染
- ECharts 图表正常交互

---

### T05: 前端持仓监控 + 设置 + 集成联调

**优先级**: P0  
**依赖**: T03, T04  
**描述**: 实现持仓监控页面、设置页面、前后端联调、路由整合、最终调试。

**文件清单**:
```
frontend/src/types/position.ts
frontend/src/api/position.ts
frontend/src/api/settings.ts
frontend/src/stores/usePositionStore.ts
frontend/src/stores/useSettingsStore.ts
frontend/src/hooks/usePositionMonitor.ts
frontend/src/pages/PositionPage.tsx
frontend/src/pages/SettingsPage.tsx
frontend/src/components/position/WatchList.tsx
frontend/src/components/position/ExitSignalPanel.tsx
frontend/src/components/position/EventCalendar.tsx
```

**验收标准**:
- 持仓监控页面能添加/删除持仓，实时显示出场信号
- 设置页面能修改信号权重、推送配置等
- 前后端联调通过，所有页面数据正常
- 路由切换流畅，无报错

---

## 6. 依赖包列表

### 6.1 后端依赖 (`backend/pyproject.toml`)

```
- fastapi>=0.115.0: Web 框架
- uvicorn[standard]>=0.32.0: ASGI 服务器
- sqlalchemy[asyncio]>=2.0.36: ORM + 异步支持
- alembic>=1.14.0: 数据库迁移
- asyncpg>=0.30.0: PostgreSQL 异步驱动
- pydantic>=2.10.0: 数据校验
- pydantic-settings>=2.6.0: 配置管理
- httpx>=0.28.0: 异步 HTTP 客户端
- apscheduler>=3.10.4: 定时任务
- pandas>=2.2.0: 数据分析
- numpy>=2.1.0: 数值计算
- loguru>=0.7.3: 日志
- python-dotenv>=1.0.0: 环境变量
```

### 6.2 前端依赖 (`frontend/package.json`)

```
- react@^18.3.0: UI 框架
- react-dom@^18.3.0: DOM 渲染
- react-router-dom@^7.0.0: 路由
- @mui/material@^6.2.0: Material UI 组件库
- @mui/icons-material@^6.2.0: Material 图标
- @emotion/react@^11.13.0: CSS-in-JS 引擎
- @emotion/styled@^11.13.0: Styled 组件
- echarts@^5.5.0: 图表库
- echarts-for-react@^3.0.2: ECharts React 封装
- @tanstack/react-query@^5.62.0: 服务端状态管理
- axios@^1.7.0: HTTP 客户端
- zustand@^5.0.0: 客户端状态管理
- dayjs@^1.11.0: 日期处理
- tailwindcss@^3.4.0: 原子化 CSS（devDep）
- typescript@^5.6.0: 类型检查（devDep）
- @types/react@^18.3.0: React 类型（devDep）
- @vitejs/plugin-react@^4.3.0: Vite React 插件（devDep）
```

---

## 7. 共享知识（跨文件约定）

### 7.1 API 响应格式

所有后端 API 统一返回格式：

```python
{
    "code": 0,          # 0=成功, 非0=错误码
    "data": {...},      # 业务数据
    "message": "ok"     # 描述信息
}
```

### 7.2 错误处理

- 后端：使用 FastAPI 全局异常处理器，统一包装为标准响应
- 前端：Axios 拦截器统一处理错误码，toast 提示用户
- 外部 API 调用：使用 `httpx` + 指数退避重试（最多3次）

### 7.3 配置管理

- 后端敏感配置通过 `.env` 文件管理（不入 Git）
- 用户可调配置存入 `app_config` 表（如信号权重、推送开关）
- 前端通过 API 获取动态配置，构建时配置通过 `vite.config.ts` 注入

### 7.4 命名规范

| 层级 | 规范 |
|------|------|
| 数据库表 | snake_case 复数（`fund_flows`） |
| Python 文件 | snake_case（`signal_engine.py`） |
| Python 类 | PascalCase（`SignalEngine`） |
| TypeScript 文件 | camelCase（`useRadarData.ts`）/ PascalCase（组件） |
| API 路径 | kebab-case（`/api/v1/exit-signals`） |
| CSS 类名 | Tailwind 原子类 + MUI sx prop |

### 7.5 数据刷新策略

| 数据类型 | 后端拉取频率 | 前端 staleTime |
|----------|-------------|---------------|
| 行情数据 | 30 秒 | 30 秒 |
| 资金流向 | 5 分钟 | 60 秒 |
| 政策信号 | 30 分钟 | 5 分钟 |
| 持仓状态 | 5 分钟 | 30 秒 |
| 静态配置 | - | 10 分钟 |

### 7.6 日期时间处理

- 后端存储：UTC 时间戳（`datetime with timezone`）
- 后端返回：ISO 8601 格式字符串
- 前端显示：使用 `dayjs` 转换为中国标准时间（UTC+8）
- 交易日期（trade_date）：使用 `date` 类型，无时区

### 7.7 缓存策略

- 内存缓存（CacheService）：行情快照、计算结果
- PostgreSQL：历史数据持久化
- 前端 React Query Cache：自动管理请求缓存
- 缓存失效：数据更新时主动 invalidate 对应 key

---

## 8. 待明确事项

| # | 事项 | 当前假设 |
|---|------|----------|
| 1 | NeoData API 的认证方式和调用频率限制 | 假设使用 API Key Header，无严格频率限制 |
| 2 | 企业微信应用的具体 corp_id / agent_id | 部署时通过 .env 配置 |
| 3 | DeepSeek API 的 token 限制和计费方式 | 假设每次政策分析不超过 4K tokens |
| 4 | 板块分类标准（申万 vs 聚源概念） | 初期使用 NeoData 返回的全量板块 |
| 5 | 历史数据回填的 API 调用成本 | 假设一次性回填无额外费用 |
| 6 | 交易日判断逻辑 | 根据 NeoData 数据有无判断是否为交易日 |

---

## 9. 任务依赖图

```mermaid
graph TD
    T01[T01: 项目基础设施<br/>配置+入口+依赖+布局]
    T02[T02: 数据层<br/>模型+拉取+缓存+调度]
    T03[T03: 核心引擎<br/>信号+政策+监控+推送+API]
    T04[T04: 前端核心页面<br/>雷达+深挖]
    T05[T05: 持仓+设置+集成联调]

    T01 --> T02
    T01 --> T04
    T02 --> T03
    T03 --> T05
    T04 --> T05
```

---

## 附录：P1/P2 扩展预留

以下功能在当前架构中预留扩展点，不在 MVP 中实现：

| 功能 | 扩展点 |
|------|--------|
| 回测引擎（P1） | 新增 `services/backtest_engine.py` + `routers/backtest.py` |
| WebSocket 实时推送（P1） | FastAPI WebSocket endpoint + 前端 useWebSocket hook |
| 多用户支持（P2） | 添加 User 模型 + JWT 认证中间件 |
| 移动端适配（P2） | Responsive breakpoints + PWA manifest |
| Redis 缓存层（P1） | 替换 CacheService 内存实现为 Redis |
