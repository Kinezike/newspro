"""Database initialization script.

Usage:
    cd backend
    python -m scripts.init_db

This script:
1. Runs alembic migrations to create all tables
2. Inserts default configuration values
"""

import asyncio
import subprocess
import sys

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text

from app.config import settings


DEFAULT_CONFIGS = [
    ("signal_policy_weight", "0.3", "float", "政策信号权重"),
    ("signal_fund_weight", "0.4", "float", "资金信号权重"),
    ("signal_tech_weight", "0.3", "float", "技术信号权重"),
    ("trailing_stop_pct", "0.08", "float", "跟踪止盈回撤比例"),
    ("stop_loss_pct", "0.10", "float", "固定止损比例"),
    ("reversal_outflow_days", "5", "int", "信号反转-连续流出天数"),
    ("time_stop_days", "30", "int", "时间止损-横盘天数"),
    ("push_frequency", "2", "int", "每日推送最大次数"),
    ("max_positions", "2", "int", "最大同时持仓数"),
]


async def insert_default_configs():
    """Insert default app_configs if table is empty."""
    engine = create_async_engine(settings.DATABASE_URL)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        result = await session.execute(text("SELECT COUNT(*) FROM app_configs"))
        count = result.scalar()

        if count == 0:
            for key, value, config_type, desc in DEFAULT_CONFIGS:
                await session.execute(
                    text(
                        "INSERT INTO app_configs (config_key, config_value, config_type, description) "
                        "VALUES (:key, :value, :type, :desc)"
                    ),
                    {"key": key, "value": value, "type": config_type, "desc": desc},
                )
            await session.commit()
            print(f"  ✅ 已插入 {len(DEFAULT_CONFIGS)} 条默认配置")
        else:
            print(f"  ⏭️  app_configs 已有 {count} 条数据，跳过")

    await engine.dispose()


def main():
    print("🗄️  SectorPulse 数据库初始化")
    print("")

    # Step 1: Run alembic migrations
    print("1. 运行数据库迁移...")
    result = subprocess.run(
        ["alembic", "upgrade", "head"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"  ❌ 迁移失败: {result.stderr}")
        sys.exit(1)
    print("  ✅ 迁移完成")

    # Step 2: Insert default configs
    print("2. 插入默认配置...")
    asyncio.run(insert_default_configs())

    print("")
    print("🎉 数据库初始化完成!")


if __name__ == "__main__":
    main()
