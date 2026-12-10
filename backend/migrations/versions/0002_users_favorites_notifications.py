"""users, favorites, notification_log; steam + trade columns on users

Revision ID: 0002_users_favorites_notifications
Revises: 0001_catalog_skins
Create Date: 2026-12-04
"""
import sqlalchemy as sa
from alembic import op

revision = "0002_users_favorites_notifications"
down_revision = "0001_catalog_skins"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("telegram_id", sa.BigInteger(), nullable=False),
        sa.Column("username", sa.String(64), nullable=True),
        sa.Column("first_name", sa.String(128), nullable=True),
        sa.Column("last_name", sa.String(128), nullable=True),
        sa.Column("language_code", sa.String(16), nullable=True),
        sa.Column("is_dev_account", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("steam_id64", sa.String(20), nullable=True),
        sa.Column("steam_username", sa.String(128), nullable=True),
        sa.Column("steam_avatar", sa.Text(), nullable=True),
        sa.Column("steam_profile_url", sa.Text(), nullable=True),
        sa.Column("steam_linked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("trade_url_encrypted", sa.Text(), nullable=True),
        sa.Column("inventory_last_synced_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("new_skins_notifications", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.create_index("ix_users_telegram_id", "users", ["telegram_id"], unique=True)
    op.create_index("ix_users_steam_id64", "users", ["steam_id64"], unique=True)

    op.create_table(
        "favorites",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("skin_id", sa.Integer(), sa.ForeignKey("catalog_skins.id", ondelete="CASCADE"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("user_id", "skin_id", name="uq_favorites_user_skin"),
    )
    op.create_index("ix_favorites_user_id", "favorites", ["user_id"])
    op.create_index("ix_favorites_skin_id", "favorites", ["skin_id"])

    op.create_table(
        "notification_log",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("kind", sa.String(32), nullable=False),
        sa.Column("dedupe_key", sa.String(128), nullable=False),
        sa.Column("sent_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("user_id", "dedupe_key", name="uq_notification_user_key"),
    )
    op.create_index("ix_notification_log_user_id", "notification_log", ["user_id"])


def downgrade() -> None:
    op.drop_table("notification_log")
    op.drop_table("favorites")
    op.drop_index("ix_users_steam_id64", table_name="users")
    op.drop_index("ix_users_telegram_id", table_name="users")
    op.drop_table("users")
