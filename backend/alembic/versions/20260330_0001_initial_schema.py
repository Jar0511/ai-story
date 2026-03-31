"""initial schema

Revision ID: 20260330_0001
Revises:
Create Date: 2026-03-30 00:00:00.000000
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260330_0001"
down_revision = None
branch_labels = None
depends_on = None


api_provider_enum = sa.Enum("openai", "anthropic", "google", name="api_provider_enum")
story_block_type_enum = sa.Enum(
    "user_content",
    "user_instruction",
    "ai_content",
    name="story_block_type_enum",
)


def upgrade() -> None:
    bind = op.get_bind()
    api_provider_enum.create(bind, checkfirst=True)
    story_block_type_enum.create(bind, checkfirst=True)

    op.create_table(
        "user_profiles",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("nickname", sa.String(length=50), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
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
        sa.UniqueConstraint("nickname", name="uq_user_profiles_nickname"),
    )

    op.create_table(
        "api_provider_keys",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("provider", api_provider_enum, nullable=False),
        sa.Column("encrypted_key", sa.Text(), nullable=False),
        sa.Column("is_valid", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("last_validated_at", sa.DateTime(timezone=True), nullable=True),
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
        sa.UniqueConstraint("provider", name="uq_api_provider_keys_provider"),
    )

    op.create_table(
        "characters",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("age", sa.Integer(), nullable=True),
        sa.Column("gender", sa.String(length=50), nullable=True),
        sa.Column("appearance", sa.Text(), nullable=True),
        sa.Column("personality", sa.Text(), nullable=True),
        sa.Column("social_background", sa.Text(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("thumbnail_path", sa.String(length=255), nullable=True),
        sa.Column("common_prompt", sa.Text(), nullable=True),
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
    )

    op.create_table(
        "character_custom_fields",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("character_id", sa.BigInteger(), nullable=False),
        sa.Column("field_name", sa.String(length=100), nullable=False),
        sa.Column("field_value", sa.Text(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.ForeignKeyConstraint(
            ["character_id"],
            ["characters.id"],
            name="fk_character_custom_fields_character_id_characters",
            ondelete="CASCADE",
        ),
    )
    op.create_index(
        "ix_character_custom_fields_character_id",
        "character_custom_fields",
        ["character_id"],
        unique=False,
    )
    op.create_index(
        "ix_character_custom_fields_character_id_sort_order",
        "character_custom_fields",
        ["character_id", "sort_order"],
        unique=False,
    )

    op.create_table(
        "stories",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("character_id", sa.BigInteger(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("story_prompt", sa.Text(), nullable=True),
        sa.Column("model_provider", api_provider_enum, nullable=True),
        sa.Column("model_name", sa.String(length=100), nullable=True),
        sa.Column("summary_text", sa.Text(), nullable=True),
        sa.Column("summary_block_cursor", sa.Integer(), nullable=True),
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
            ["character_id"],
            ["characters.id"],
            name="fk_stories_character_id_characters",
            ondelete="RESTRICT",
        ),
    )
    op.create_index("ix_stories_character_id", "stories", ["character_id"], unique=False)

    op.create_table(
        "story_blocks",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=False), primary_key=True),
        sa.Column("story_id", sa.BigInteger(), nullable=False),
        sa.Column("block_type", story_block_type_enum, nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("order_index", sa.Integer(), nullable=False),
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
            ["story_id"],
            ["stories.id"],
            name="fk_story_blocks_story_id_stories",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint("story_id", "order_index", name="uq_story_blocks_story_id_order_index"),
    )
    op.create_index("ix_story_blocks_story_id", "story_blocks", ["story_id"], unique=False)
    op.create_index(
        "ix_story_blocks_story_id_order_index",
        "story_blocks",
        ["story_id", "order_index"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_story_blocks_story_id_order_index", table_name="story_blocks")
    op.drop_index("ix_story_blocks_story_id", table_name="story_blocks")
    op.drop_table("story_blocks")

    op.drop_index("ix_stories_character_id", table_name="stories")
    op.drop_table("stories")

    op.drop_index("ix_character_custom_fields_character_id_sort_order", table_name="character_custom_fields")
    op.drop_index("ix_character_custom_fields_character_id", table_name="character_custom_fields")
    op.drop_table("character_custom_fields")

    op.drop_table("characters")
    op.drop_table("api_provider_keys")
    op.drop_table("user_profiles")

    bind = op.get_bind()
    story_block_type_enum.drop(bind, checkfirst=True)
    api_provider_enum.drop(bind, checkfirst=True)
