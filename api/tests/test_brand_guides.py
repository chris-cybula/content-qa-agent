# Tests: per-site brand guides
# BRAND_GUIDES picks a guide by the sitemap's path prefix; every other site falls back to BRAND_GUIDE_FILE.

import json
from collections.abc import AsyncIterator, Callable
from decimal import Decimal
from pathlib import Path
from typing import Any

import httpx
import httpx2
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.claude import GuardedClaude, get_guarded_claude
from app.config import API_DIR, Settings, get_settings
from app.http_client import get_http_client
from app.main import app
from tests.fakes import claude_reply, fake_claude, fake_client

pytestmark = pytest.mark.anyio

CLINIC_SITEMAP_URL = "https://sites.test/clinic/sitemap.xml"

CLINIC_SITEMAP = b"""<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://sites.test/clinic/</loc></url>
</urlset>"""

CLINIC_HOME = b"""<html lang="en-GB"><head><title>Clinic</title>
<meta name="description" content="A calm dental clinic in the middle of town, open six days a week for check-ups.">
</head><body><h1>Welcome</h1><p>We take our time with every patient.</p></body></html>"""

DEFAULT_GUIDE = "# Default brand guide\n\nWrite plainly."

CLINIC_GUIDE = "# Clinic brand guide\n\nCalm and reassuring. Never rush patients."

Guides = tuple[Path, Path]


@pytest.fixture
def guides(tmp_path: Path) -> Guides:
    default = tmp_path / "brand-guide.md"
    default.write_text(DEFAULT_GUIDE, encoding="utf-8")
    clinic = tmp_path / "clinic" / "brand-guide.md"
    clinic.parent.mkdir()
    clinic.write_text(CLINIC_GUIDE, encoding="utf-8")
    return default, clinic


def guide_settings(default: Path, site_guides: dict[str, Path]) -> Settings:
    return Settings(
        _env_file=None, max_pages=10, brand_guide_file=default, brand_guides=site_guides
    )


def test_a_matching_path_prefix_picks_the_sites_guide(guides: Guides) -> None:
    default, clinic = guides
    settings = guide_settings(default, {"/clinic/": clinic})

    assert settings.read_brand_guide(CLINIC_SITEMAP_URL) == CLINIC_GUIDE


def test_other_sites_fall_back_to_brand_guide_file(guides: Guides) -> None:
    default, clinic = guides
    settings = guide_settings(default, {"/clinic/": clinic})

    assert settings.read_brand_guide("https://sites.test/sitemap.xml") == DEFAULT_GUIDE
    assert settings.read_brand_guide("https://sites.test/clinic-news/sitemap.xml") == DEFAULT_GUIDE
    assert settings.read_brand_guide() == DEFAULT_GUIDE


def test_the_longest_matching_prefix_wins(guides: Guides) -> None:
    default, clinic = guides
    settings = guide_settings(Path("unused.md"), {"/": default, "/clinic/": clinic})

    assert settings.read_brand_guide(CLINIC_SITEMAP_URL) == CLINIC_GUIDE
    assert settings.read_brand_guide("https://sites.test/sitemap.xml") == DEFAULT_GUIDE


def test_brand_guides_are_read_as_json_with_paths_from_the_api_folder(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("BRAND_GUIDES", '{"/clinic/": "../demo-site/clinic/brand-guide.md"}')

    settings = Settings(_env_file=None)

    assert settings.brand_guides == {"/clinic/": Path("../demo-site/clinic/brand-guide.md")}
    assert settings.brand_guide_path(CLINIC_SITEMAP_URL) == (
        API_DIR / "../demo-site/clinic/brand-guide.md"
    )


@pytest.mark.parametrize("value", ["", "  "])
def test_an_empty_brand_guides_setting_means_no_site_guides(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv("BRAND_GUIDES", value)

    assert Settings(_env_file=None).brand_guides == {}


UseSettings = Callable[[Settings], None]


@pytest.fixture
async def clinic_site() -> AsyncIterator[UseSettings]:
    fake = fake_client(
        {
            CLINIC_SITEMAP_URL: (200, CLINIC_SITEMAP, {"content-type": "application/xml"}),
            "https://sites.test/clinic/": (200, CLINIC_HOME),
        }
    )
    app.dependency_overrides[get_http_client] = lambda: fake

    def use(settings: Settings) -> None:
        app.dependency_overrides[get_settings] = lambda: settings

    yield use
    app.dependency_overrides.pop(get_http_client, None)
    app.dependency_overrides.pop(get_settings, None)
    await fake.aclose()


@pytest.fixture
async def claude_bodies(
    test_sessions: async_sessionmaker[AsyncSession],
) -> AsyncIterator[list[dict[str, Any]]]:
    bodies: list[dict[str, Any]] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        bodies.append(json.loads(request.content))
        return claude_reply(json.dumps({"findings": []}))

    guard = GuardedClaude(fake_claude(handler), test_sessions, Decimal("3"), 8192)
    app.dependency_overrides[get_guarded_claude] = lambda: guard
    yield bodies
    app.dependency_overrides.pop(get_guarded_claude, None)
    await guard.aclose()


async def crawl_clinic(client: httpx.AsyncClient) -> int:
    response = await client.post("/crawl", json={"sitemap_url": CLINIC_SITEMAP_URL})
    assert response.status_code == 200
    return response.json()["run_id"]


async def test_ai_checks_send_the_guide_for_the_runs_site(
    client: httpx.AsyncClient,
    guides: Guides,
    clinic_site: UseSettings,
    claude_bodies: list[dict[str, Any]],
) -> None:
    default, clinic = guides
    clinic_site(guide_settings(default, {"/clinic/": clinic}))
    run_id = await crawl_clinic(client)

    response = await client.post(f"/runs/{run_id}/ai-checks")

    assert response.status_code == 200
    [body] = claude_bodies
    assert body["system"][0]["text"].endswith(f"<brand_guide>\n{CLINIC_GUIDE}\n</brand_guide>")


async def test_a_missing_site_guide_fails_before_any_call(
    client: httpx.AsyncClient,
    guides: Guides,
    clinic_site: UseSettings,
    claude_bodies: list[dict[str, Any]],
) -> None:
    default, clinic = guides
    clinic_site(guide_settings(default, {"/clinic/": clinic.with_name("missing.md")}))
    run_id = await crawl_clinic(client)

    response = await client.post(f"/runs/{run_id}/ai-checks")

    assert response.status_code == 500
    assert response.json()["detail"].startswith("Can't read BRAND_GUIDES")
    assert claude_bodies == []
