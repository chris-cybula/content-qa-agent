# Tests: adding, listing and removing websites
# Sitemap found from the address, names, duplicates refused, edits that move runs, and removal that keeps Claude calls.

from collections.abc import AsyncIterator

import httpx
import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.config import Settings, get_settings
from app.http_client import get_http_client
from app.main import app
from app.sites import default_name, site_url_for, sitemap_url_for
from app.tables import ClaudeCall, Run
from tests.fakes import fake_client

pytestmark = pytest.mark.anyio

SITEMAP = b"""<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://bakery.test/shop/</loc></url>
  <url><loc>https://bakery.test/shop/bread.html</loc></url>
</urlset>"""


@pytest.fixture
async def fake_bakery() -> AsyncIterator[None]:
    fake = fake_client(
        {
            "https://bakery.test/shop/sitemap.xml": (
                200,
                SITEMAP,
                {"content-type": "application/xml"},
            ),
            "https://bakery.test/new/sitemap.xml": (
                200,
                SITEMAP.replace(b"/shop/", b"/new/"),
                {"content-type": "application/xml"},
            ),
            "https://bakery.test/broken/sitemap.xml": (200, b"<html>not xml"),
            "https://bakery.test/shop/": (200, b'<link rel="icon" href="icon.svg">'),
            "https://bakery.test/shop/icon.svg": (
                200,
                b"<svg/>",
                {"content-type": "image/svg+xml"},
            ),
        }
    )
    app.dependency_overrides[get_http_client] = lambda: fake
    app.dependency_overrides[get_settings] = lambda: Settings(_env_file=None, max_pages=10)
    yield
    app.dependency_overrides.pop(get_http_client, None)
    app.dependency_overrides.pop(get_settings, None)
    await fake.aclose()


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://bakery.test/shop/", "https://bakery.test/shop/sitemap.xml"),
        ("https://bakery.test/shop", "https://bakery.test/shop/sitemap.xml"),
        ("https://bakery.test", "https://bakery.test/sitemap.xml"),
        ("https://bakery.test/shop/map.xml", "https://bakery.test/shop/map.xml"),
    ],
)
def test_sitemap_url_is_found_from_the_site_address(url: str, expected: str) -> None:
    assert sitemap_url_for(url) == expected


def test_site_address_and_default_name_come_from_the_sitemap() -> None:
    assert site_url_for("https://bakery.test/shop/sitemap.xml") == "https://bakery.test/shop/"
    assert default_name("https://bakery.test/shop/") == "bakery.test"
    assert default_name("https://bakery.test/") == "bakery.test"


async def test_added_site_is_listed_with_its_page_count(
    client: httpx.AsyncClient, fake_bakery: None
) -> None:
    response = await client.post(
        "/sites", json={"url": "https://bakery.test/shop/", "name": "  Crumb & Co  "}
    )
    listed = (await client.get("/sites")).json()

    assert response.status_code == 201
    added = response.json()
    assert added["name"] == "Crumb & Co"
    assert added["site_url"] == "https://bakery.test/shop/"
    assert added["sitemap_url"] == "https://bakery.test/shop/sitemap.xml"
    assert added["page_count"] == 2
    assert [site["id"] for site in listed] == [added["id"]]


async def test_site_without_a_name_is_named_after_its_host(
    client: httpx.AsyncClient, fake_bakery: None
) -> None:
    response = await client.post("/sites", json={"url": "https://bakery.test/shop/sitemap.xml"})

    assert response.json()["name"] == "bakery.test"


async def test_same_sitemap_cannot_be_added_twice(
    client: httpx.AsyncClient, fake_bakery: None
) -> None:
    await client.post("/sites", json={"url": "https://bakery.test/shop/", "name": "Crumb"})
    response = await client.post("/sites", json={"url": "https://bakery.test/shop"})

    assert response.status_code == 409
    assert "Crumb" in response.json()["detail"]


async def test_site_with_an_unreadable_sitemap_is_not_saved(
    client: httpx.AsyncClient, fake_bakery: None
) -> None:
    broken = await client.post("/sites", json={"url": "https://bakery.test/broken/"})
    missing = await client.post("/sites", json={"url": "https://bakery.test/nothing/"})

    assert broken.status_code == 422
    assert broken.json()["detail"].startswith("The sitemap couldn't be read")
    assert missing.status_code == 422
    assert (await client.get("/sites")).json() == []


async def test_removed_site_is_gone(client: httpx.AsyncClient, fake_bakery: None) -> None:
    added = (await client.post("/sites", json={"url": "https://bakery.test/shop/"})).json()

    first = await client.delete(f"/sites/{added['id']}")
    second = await client.delete(f"/sites/{added['id']}")

    assert first.status_code == 204
    assert second.status_code == 404
    assert (await client.get("/sites")).json() == []


async def add_runs(sessions: async_sessionmaker[AsyncSession], *runs: Run) -> list[int]:
    async with sessions() as session:
        session.add_all(runs)
        await session.commit()
        return [run.id for run in runs]


async def test_removed_site_takes_its_runs_but_keeps_their_claude_calls(
    client: httpx.AsyncClient,
    fake_bakery: None,
    test_sessions: async_sessionmaker[AsyncSession],
) -> None:
    added = (await client.post("/sites", json={"url": "https://bakery.test/shop/"})).json()
    gone_id, kept_id = await add_runs(
        test_sessions,
        Run(sitemap_url=added["sitemap_url"], status="finished"),
        Run(sitemap_url="https://other.test/sitemap.xml", status="finished"),
    )
    async with test_sessions() as session:
        session.add(
            ClaudeCall(
                run_id=gone_id,
                purpose="page-check",
                model="claude-haiku-5-5",
                status="finished",
                max_tokens=100,
                reserved_microdollars=500,
                cost_microdollars=400,
            )
        )
        await session.commit()

    response = await client.delete(f"/sites/{added['id']}")

    assert response.status_code == 204
    assert [run["id"] for run in (await client.get("/runs")).json()] == [kept_id]
    async with test_sessions() as session:
        calls = (await session.scalars(select(ClaudeCall))).all()
    assert [(call.run_id, call.cost_microdollars) for call in calls] == [(None, 400)]


async def test_saved_sites_filter_leaves_out_runs_of_unsaved_sitemaps(
    client: httpx.AsyncClient,
    fake_bakery: None,
    test_sessions: async_sessionmaker[AsyncSession],
) -> None:
    added = (await client.post("/sites", json={"url": "https://bakery.test/shop/"})).json()
    site_id, eval_id = await add_runs(
        test_sessions,
        Run(sitemap_url=added["sitemap_url"], status="finished"),
        Run(sitemap_url="https://shop.test/evals/clean/sitemap.xml", status="finished"),
    )

    saved = await client.get("/runs", params={"saved_sites": "true"})
    count = await client.get("/runs/count", params={"saved_sites": "true"})

    assert [run["id"] for run in saved.json()] == [site_id]
    assert count.json() == {"total": 1}
    assert [run["id"] for run in (await client.get("/runs")).json()] == [eval_id, site_id]


async def test_site_with_a_check_in_progress_cant_be_removed(
    client: httpx.AsyncClient,
    fake_bakery: None,
    test_sessions: async_sessionmaker[AsyncSession],
) -> None:
    added = (
        await client.post("/sites", json={"url": "https://bakery.test/shop/", "name": "Crumb"})
    ).json()
    await add_runs(test_sessions, Run(sitemap_url=added["sitemap_url"], status="running"))

    response = await client.delete(f"/sites/{added['id']}")

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Crumb has a check in progress. Stop it, then delete the site."
    )
    assert len((await client.get("/sites")).json()) == 1
    assert len((await client.get("/runs")).json()) == 1


async def test_edited_name_is_saved_and_an_empty_name_falls_back_to_the_address(
    client: httpx.AsyncClient, fake_bakery: None
) -> None:
    added = (await client.post("/sites", json={"url": "https://bakery.test/shop/"})).json()

    renamed = await client.patch(
        f"/sites/{added['id']}", json={"url": "https://bakery.test/shop/", "name": " Crumb "}
    )
    cleared = await client.patch(
        f"/sites/{added['id']}", json={"url": "https://bakery.test/shop/", "name": ""}
    )

    assert renamed.status_code == 200
    assert renamed.json()["name"] == "Crumb"
    assert cleared.json()["name"] == "bakery.test"


async def test_new_address_moves_the_runs_to_the_new_sitemap(
    client: httpx.AsyncClient,
    fake_bakery: None,
    test_sessions: async_sessionmaker[AsyncSession],
) -> None:
    shop = (
        await client.post("/sites", json={"url": "https://bakery.test/shop/", "name": "Crumb"})
    ).json()
    await add_runs(test_sessions, Run(sitemap_url=shop["sitemap_url"], status="done"))

    moved = await client.patch(
        f"/sites/{shop['id']}", json={"url": "https://bakery.test/new/", "name": "Crumb"}
    )

    assert moved.status_code == 200
    assert moved.json()["site_url"] == "https://bakery.test/new/"
    assert moved.json()["sitemap_url"] == "https://bakery.test/new/sitemap.xml"
    assert moved.json()["page_count"] == 2
    assert [run["sitemap_url"] for run in (await client.get("/runs")).json()] == [
        "https://bakery.test/new/sitemap.xml"
    ]


async def test_address_already_used_by_another_site_is_refused(
    client: httpx.AsyncClient, fake_bakery: None
) -> None:
    await client.post("/sites", json={"url": "https://bakery.test/shop/", "name": "Crumb"})
    other = (await client.post("/sites", json={"url": "https://bakery.test/new/"})).json()

    response = await client.patch(
        f"/sites/{other['id']}", json={"url": "https://bakery.test/shop/", "name": "Other"}
    )

    assert response.status_code == 409
    assert "Crumb" in response.json()["detail"]


async def test_address_change_is_checked_before_it_is_saved(
    client: httpx.AsyncClient,
    fake_bakery: None,
    test_sessions: async_sessionmaker[AsyncSession],
) -> None:
    shop = (
        await client.post("/sites", json={"url": "https://bakery.test/shop/", "name": "Crumb"})
    ).json()
    await add_runs(test_sessions, Run(sitemap_url=shop["sitemap_url"], status="done"))

    broken = await client.patch(
        f"/sites/{shop['id']}", json={"url": "https://bakery.test/broken/", "name": "Crumb"}
    )
    missing = await client.patch(
        "/sites/999", json={"url": "https://bakery.test/shop/", "name": "Crumb"}
    )

    assert broken.status_code == 422
    assert missing.status_code == 404
    assert (await client.get("/sites")).json()[0]["sitemap_url"] == shop["sitemap_url"]
    assert [run["sitemap_url"] for run in (await client.get("/runs")).json()] == [
        shop["sitemap_url"]
    ]


async def test_sites_show_the_favicon_found_on_their_homepage(
    client: httpx.AsyncClient, fake_bakery: None
) -> None:
    added = (await client.post("/sites", json={"url": "https://bakery.test/shop/"})).json()
    listed = (await client.get("/sites")).json()

    assert added["favicon_url"] == "https://bakery.test/shop/icon.svg"
    assert listed[0]["favicon_url"] == "https://bakery.test/shop/icon.svg"
