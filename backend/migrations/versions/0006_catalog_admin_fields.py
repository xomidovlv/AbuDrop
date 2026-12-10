"""Add admin catalog visibility and merchandising fields."""
from alembic import op
import sqlalchemy as sa

revision = "0006_catalog_admin_fields"
down_revision = "0005_marketplace_commission"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("catalog_skins", sa.Column("is_visible", sa.Boolean(), server_default=sa.true(), nullable=False))
    op.add_column("catalog_skins", sa.Column("is_featured", sa.Boolean(), server_default=sa.false(), nullable=False))
    op.add_column("catalog_skins", sa.Column("is_new", sa.Boolean(), server_default=sa.false(), nullable=False))


def downgrade() -> None:
    op.drop_column("catalog_skins", "is_new")
    op.drop_column("catalog_skins", "is_featured")
    op.drop_column("catalog_skins", "is_visible")
