# Migration b7e4d2a9c815
# Adds ai_status to runs: queued, running, finished, stopped or failed while and after the AI checks run.

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "b7e4d2a9c815"
down_revision: str | Sequence[str] | None = "f4b2c8d1a7e3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("runs", sa.Column("ai_status", sa.String(length=20), nullable=True))


def downgrade() -> None:
    op.drop_column("runs", "ai_status")
