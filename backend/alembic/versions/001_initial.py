"""Initial migration: create all tables.

Revision ID: 001_initial
Revises:
Create Date: 2024-01-01 00:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create all application tables."""
    # sectors table
    op.create_table(
        "sectors",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("sector_code", sa.String(length=20), nullable=False),
        sa.Column("sector_name", sa.String(length=100), nullable=False),
        sa.Column(
            "sector_type",
            sa.Enum("industry", "concept", name="sector_type_enum"),
            nullable=False,
        ),
        sa.Column("latest_price", sa.Float(), nullable=True),
        sa.Column("change_pct", sa.Float(), nullable=True),
        sa.Column("volume", sa.BigInteger(), nullable=True),
        sa.Column("turnover", sa.BigInteger(), nullable=True),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("sector_code"),
    )
    op.create_index("ix_sectors_sector_code", "sectors", ["sector_code"])
    op.create_index("ix_sectors_sector_type", "sectors", ["sector_type"])

    # sector_dailies table
    op.create_table(
        "sector_dailies",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("sector_id", sa.Integer(), nullable=False),
        sa.Column("trade_date", sa.Date(), nullable=False),
        sa.Column("open_price", sa.Float(), nullable=True),
        sa.Column("close_price", sa.Float(), nullable=True),
        sa.Column("high_price", sa.Float(), nullable=True),
        sa.Column("low_price", sa.Float(), nullable=True),
        sa.Column("volume", sa.BigInteger(), nullable=True),
        sa.Column("turnover", sa.BigInteger(), nullable=True),
        sa.Column("change_pct", sa.Float(), nullable=True),
        sa.Column("ma5", sa.Float(), nullable=True),
        sa.Column("ma10", sa.Float(), nullable=True),
        sa.Column("ma20", sa.Float(), nullable=True),
        sa.Column("macd", sa.Float(), nullable=True),
        sa.Column("macd_signal", sa.Float(), nullable=True),
        sa.Column("macd_hist", sa.Float(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["sector_id"], ["sectors.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("sector_id", "trade_date", name="uq_sector_daily"),
    )
    op.create_index("ix_sector_dailies_trade_date", "sector_dailies", ["trade_date"])
    op.create_index("ix_sector_dailies_sector_id", "sector_dailies", ["sector_id"])

    # fund_flows table
    op.create_table(
        "fund_flows",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("sector_id", sa.Integer(), nullable=False),
        sa.Column("trade_date", sa.Date(), nullable=False),
        sa.Column("net_inflow", sa.Float(), nullable=True),
        sa.Column("main_inflow", sa.Float(), nullable=True),
        sa.Column("north_inflow", sa.Float(), nullable=True),
        sa.Column("margin_balance", sa.Float(), nullable=True),
        sa.Column("etf_share_change", sa.Float(), nullable=True),
        sa.Column("consecutive_inflow_days", sa.Integer(), default=0, nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["sector_id"], ["sectors.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("sector_id", "trade_date", name="uq_fund_flow"),
    )
    op.create_index("ix_fund_flows_trade_date", "fund_flows", ["trade_date"])
    op.create_index("ix_fund_flows_sector_id", "fund_flows", ["sector_id"])

    # policies table
    op.create_table(
        "policies",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("title", sa.String(length=500), nullable=False),
        sa.Column("source", sa.String(length=200), nullable=True),
        sa.Column("content_summary", sa.Text(), nullable=True),
        sa.Column("publish_time", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "impact_level",
            sa.Enum("high", "medium", "low", name="impact_level_enum"),
            nullable=True,
        ),
        sa.Column(
            "validity_period",
            sa.Enum("short", "medium", "long", name="validity_period_enum"),
            nullable=True,
        ),
        sa.Column("raw_content", sa.Text(), nullable=True),
        sa.Column("analyzed_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_policies_publish_time", "policies", ["publish_time"])

    # policy_sector_mappings table
    op.create_table(
        "policy_sector_mappings",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("policy_id", sa.Integer(), nullable=False),
        sa.Column("sector_id", sa.Integer(), nullable=False),
        sa.Column("benefit_score", sa.Float(), nullable=True),
        sa.Column("reasoning", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["policy_id"], ["policies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["sector_id"], ["sectors.id"], ondelete="CASCADE"),
    )
    op.create_index(
        "ix_policy_sector_mappings_policy_id", "policy_sector_mappings", ["policy_id"]
    )
    op.create_index(
        "ix_policy_sector_mappings_sector_id", "policy_sector_mappings", ["sector_id"]
    )

    # signals table
    op.create_table(
        "signals",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("sector_id", sa.Integer(), nullable=False),
        sa.Column("trade_date", sa.Date(), nullable=False),
        sa.Column("policy_score", sa.Float(), nullable=True),
        sa.Column("fund_score", sa.Float(), nullable=True),
        sa.Column("tech_score", sa.Float(), nullable=True),
        sa.Column("composite_score", sa.Float(), nullable=True),
        sa.Column("signal_type", sa.String(length=50), nullable=True),
        sa.Column("is_resonance", sa.Boolean(), default=False, nullable=True),
        sa.Column(
            "calculated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["sector_id"], ["sectors.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("sector_id", "trade_date", name="uq_signal"),
    )
    op.create_index("ix_signals_trade_date", "signals", ["trade_date"])
    op.create_index("ix_signals_sector_id", "signals", ["sector_id"])
    op.create_index("ix_signals_composite_score", "signals", ["composite_score"])

    # positions table
    op.create_table(
        "positions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("etf_code", sa.String(length=20), nullable=False),
        sa.Column("etf_name", sa.String(length=100), nullable=True),
        sa.Column("sector_id", sa.Integer(), nullable=False),
        sa.Column("entry_price", sa.Float(), nullable=False),
        sa.Column("entry_date", sa.Date(), nullable=False),
        sa.Column("highest_price", sa.Float(), nullable=True),
        sa.Column("current_price", sa.Float(), nullable=True),
        sa.Column(
            "status",
            sa.Enum("active", "exited", name="position_status_enum"),
            default="active",
            nullable=False,
        ),
        sa.Column("exit_reason", sa.String(length=200), nullable=True),
        sa.Column("exit_date", sa.Date(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["sector_id"], ["sectors.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_positions_status", "positions", ["status"])
    op.create_index("ix_positions_sector_id", "positions", ["sector_id"])

    # exit_signals table
    op.create_table(
        "exit_signals",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("position_id", sa.Integer(), nullable=False),
        sa.Column(
            "signal_type",
            sa.Enum(
                "take_profit", "stop_loss", "reversal", "time_stop",
                name="exit_signal_type_enum",
            ),
            nullable=False,
        ),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("trigger_value", sa.Float(), nullable=True),
        sa.Column("is_triggered", sa.Boolean(), default=False, nullable=False),
        sa.Column("triggered_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["position_id"], ["positions.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_exit_signals_position_id", "exit_signals", ["position_id"])
    op.create_index("ix_exit_signals_is_triggered", "exit_signals", ["is_triggered"])

    # app_configs table
    op.create_table(
        "app_configs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("config_key", sa.String(length=100), nullable=False, unique=True),
        sa.Column("config_value", sa.Text(), nullable=True),
        sa.Column(
            "config_type",
            sa.Enum("str", "int", "float", "bool", "json", name="config_type_enum"),
            default="str",
            nullable=False,
        ),
        sa.Column("description", sa.String(length=500), nullable=True),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_app_configs_config_key", "app_configs", ["config_key"], unique=True)


def downgrade() -> None:
    """Drop all application tables."""
    op.drop_table("exit_signals")
    op.drop_table("positions")
    op.drop_table("signals")
    op.drop_table("policy_sector_mappings")
    op.drop_table("policies")
    op.drop_table("fund_flows")
    op.drop_table("sector_dailies")
    op.drop_table("sectors")

    # Drop enum types
    op.execute("DROP TYPE IF EXISTS sector_type_enum")
    op.execute("DROP TYPE IF EXISTS impact_level_enum")
    op.execute("DROP TYPE IF EXISTS validity_period_enum")
    op.execute("DROP TYPE IF EXISTS position_status_enum")
    op.execute("DROP TYPE IF EXISTS exit_signal_type_enum")
    op.execute("DROP TYPE IF EXISTS config_type_enum")
