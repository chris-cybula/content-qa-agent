# Migration c5a8e1f3b902
# Creates the sites table: websites people add in the dashboard, one row per sitemap.

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c5a8e1f3b902"
down_revision: str | Sequence[str] | None = "b7e4d2a9c815"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "sites",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("site_url", sa.Text(), nullable=False),
        sa.Column("sitemap_url", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("sitemap_url"),
    )


def downgrade() -> None:
    op.drop_table("sites")
