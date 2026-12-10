"""create catalog_skins

Revision ID: 0001_catalog_skins
Revises:
Create Date: 2026-12-04
"""
import sqlalchemy as sa
from alembic import op

revision = "0001_catalog_skins"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "catalog_skins",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("provider", sa.String(32), nullable=False),
        sa.Column("source_id", sa.String(128), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("weapon", sa.String(128), nullable=True),
        sa.Column("category", sa.String(64), nullable=True),
        sa.Column("pattern", sa.String(128), nullable=True),
        sa.Column("wear", sa.String(64), nullable=True),
        sa.Column("stattrak", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("souvenir", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("rarity", sa.String(64), nullable=True),
        sa.Column("rarity_color", sa.String(16), nullable=True),
        sa.Column("paint_index", sa.String(16), nullable=True),
        sa.Column("min_float", sa.Float(), nullable=True),
        sa.Column("max_float", sa.Float(), nullable=True),
        sa.Column("image", sa.Text(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("synced_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("provider", "source_id", name="uq_catalog_provider_source"),
    )
    op.create_index("ix_catalog_skins_provider", "catalog_skins", ["provider"])
    op.create_index("ix_catalog_skins_weapon", "catalog_skins", ["weapon"])
    op.create_index("ix_catalog_skins_category", "catalog_skins", ["category"])
    op.create_index("ix_catalog_skins_wear", "catalog_skins", ["wear"])
    op.create_index("ix_catalog_skins_name", "catalog_skins", ["name"])


def downgrade() -> None:
    op.drop_table("catalog_skins")
