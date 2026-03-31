"""add auth sessions

Revision ID: 20260330_0002
Revises: 20260330_0001
Create Date: 2026-03-30 00:30:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260330_0002"
down_revision = "20260330_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "auth_sessions",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("user_profile_id", sa.BigInteger(), nullable=False),
        sa.Column("session_token_hash", sa.String(length=64), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.ForeignKeyConstraint(
            ["user_profile_id"],
            ["user_profiles.id"],
            name="fk_auth_sessions_user_profile_id_user_profiles",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint("session_token_hash", name="uq_auth_sessions_session_token_hash"),
    )
    op.create_index("ix_auth_sessions_user_profile_id", "auth_sessions", ["user_profile_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_auth_sessions_user_profile_id", table_name="auth_sessions")
    op.drop_table("auth_sessions")
