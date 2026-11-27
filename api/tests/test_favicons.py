# Tests: finding a site's favicon
# The icon the homepage links to, then favicon.ico at the root, else an empty string.

import pytest

from app.favicons import find_favicon
from tests.fakes import fake_client

pytestmark = pytest.mark.anyio

SVG = {"content-type": "image/svg+xml"}
ICO = {"content-type": "image/x-icon"}


async def favicon_for(
    routes: dict[str, tuple[int, bytes] | tuple[int, bytes, dict[str, str]]],
) -> str:
    client = fake_client(routes)
    try:
        return await find_favicon(client, "https://bakery.test/shop/")
    finally:
        await client.aclose()


async def test_icon_linked_from_the_homepage_is_used() -> None:
    page = b'<html><head><link rel="icon" href="icon.svg"></head></html>'

    found = await favicon_for(
        {
            "https://bakery.test/shop/": (200, page),
            "https://bakery.test/shop/icon.svg": (200, b"<svg/>", SVG),
            "https://bakery.test/favicon.ico": (200, b"ico", ICO),
        }
    )

    assert found == "https://bakery.test/shop/icon.svg"


async def test_shortcut_icon_rel_counts_and_a_missing_one_is_skipped() -> None:
    page = (
        b'<link rel="apple-touch-icon" href="/gone.png">'
        b'<link rel="Shortcut Icon" href="/missing.png">'
        b'<link rel="icon" href="/real.png">'
    )

    found = await favicon_for(
        {
            "https://bakery.test/shop/": (200, page),
            "https://bakery.test/real.png": (200, b"png", {"content-type": "image/png"}),
        }
    )

    assert found == "https://bakery.test/real.png"


async def test_falls_back_to_favicon_ico_at_the_root() -> None:
    found = await favicon_for(
        {
            "https://bakery.test/shop/": (200, b"<html><head></head></html>"),
            "https://bakery.test/favicon.ico": (200, b"ico", ICO),
        }
    )

    assert found == "https://bakery.test/favicon.ico"


async def test_site_without_an_icon_gets_an_empty_string() -> None:
    page = b'<link rel="icon" href="data:image/png;base64,AAAA">'

    found = await favicon_for(
        {
            "https://bakery.test/shop/": (200, page),
            "https://bakery.test/favicon.ico": (200, b"<html>soft 404</html>"),
        }
    )

    assert found == ""
