# Migration d9f2b6c4e1a7
# Saves the three demo sites as ordinary sites, so they can be deleted and added back by their link.
# They are served on DEMO_SITE_URL (default http://localhost:8080); a sitemap that is already saved is skipped.

import os
from collections.abc import Sequence
from datetime import UTC, datetime

import sqlalchemy as sa
from alembic import op

revision: str = "d9f2b6c4e1a7"
down_revision: str | Sequence[str] | None = "c5a8e1f3b902"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

DEMO_SITES = [
    ("Little Shapes", "/"),
    ("Stillwater Dental", "/stillwater/"),
    ("Wildfell", "/wildfell/"),
]

sites = sa.table(
    "sites",
    sa.column("name", sa.String),
    sa.column("site_url", sa.Text),
    sa.column("sitemap_url", sa.Text),
    sa.column("created_at", sa.DateTime(timezone=True)),
)


def demo_rows() -> list[dict[str, object]]:
    base = os.environ.get("DEMO_SITE_URL", "http://localhost:8080").rstrip("/")
    now = datetime.now(UTC)
    return [
        {
            "name": name,
            "site_url": f"{base}{path}",
            "sitemap_url": f"{base}{path}sitemap.xml",
            "created_at": now,
        }
        for name, path in DEMO_SITES
    ]


def upgrade() -> None:
    connection = op.get_bind()
    saved = set(connection.scalars(sa.select(sites.c.sitemap_url)))
    rows = [row for row in demo_rows() if row["sitemap_url"] not in saved]
    if rows:
        op.bulk_insert(sites, rows)


def downgrade() -> None:
    urls = [row["sitemap_url"] for row in demo_rows()]
    op.execute(sites.delete().where(sites.c.sitemap_url.in_(urls)))
