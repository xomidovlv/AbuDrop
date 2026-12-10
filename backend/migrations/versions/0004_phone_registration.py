"""Add phone registration columns to users."""
from alembic import op
import sqlalchemy as sa

revision = "0004_phone_registration"
down_revision = "0003_admin_moderation_broadcast"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
    op.add_column("users", sa.Column("phone_number_encrypted", sa.Text(), nullable=True))
    op.add_column("users", sa.Column("phone_number_hash", sa.String(length=64), nullable=True))
    op.add_column("users", sa.Column("phone_verified", sa.Boolean(), server_default="false", nullable=False))
    op.add_column("users", sa.Column("registered_at", sa.DateTime(timezone=True), nullable=True))
    op.create_index("ix_users_phone_number_hash", "users", ["phone_number_hash"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_users_phone_number_hash", table_name="users")
    op.drop_column("users", "registered_at")
    op.drop_column("users", "phone_verified")
    op.drop_column("users", "phone_number_hash")
    op.drop_column("users", "phone_number_encrypted")
    op.drop_column("users", "updated_at")
