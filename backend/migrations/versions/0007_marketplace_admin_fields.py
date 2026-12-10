"""Add admin order operations fields."""
from alembic import op
import sqlalchemy as sa

revision = "0007_marketplace_admin_fields"
down_revision = "0006_catalog_admin_fields"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("orders", sa.Column("admin_note", sa.Text(), nullable=True))
    op.add_column("orders", sa.Column("refund_reason", sa.Text(), nullable=True))
    op.add_column("orders", sa.Column("trade_confirmed_at", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column("orders", "trade_confirmed_at")
    op.drop_column("orders", "refund_reason")
    op.drop_column("orders", "admin_note")
