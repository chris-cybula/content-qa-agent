# Migration e3b7c9d1f2a4
# Adds sites.favicon_url: the site's icon, "" when it has none, NULL until it has been looked up.

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "e3b7c9d1f2a4"
down_revision: str | Sequence[str] | None = "d9f2b6c4e1a7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("sites", sa.Column("favicon_url", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("sites", "favicon_url")
