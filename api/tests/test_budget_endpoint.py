# Tests: the monthly budget endpoint
# This month's Claude spend from the call log, the monthly limit from settings and the reset date.

from collections.abc import Iterator
from datetime import UTC, date, datetime
from decimal import Decimal

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.budget import monthly_budget, next_month_start
from app.config import Settings, get_settings
from app.main import app
from app.tables import ClaudeCall, utc_now

pytestmark = pytest.mark.anyio


def logged_call(cost: int, created_at: datetime) -> ClaudeCall:
    return ClaudeCall(
        purpose="page-check",
        model="claude-haiku-5-5",
        status="answered",
        max_tokens=100,
        reserved_microdollars=cost,
        cost_microdollars=cost,
        created_at=created_at,
    )


@pytest.fixture
def three_dollar_limit() -> Iterator[None]:
    app.dependency_overrides[get_settings] = lambda: Settings(
        _env_file=None, claude_monthly_budget_usd=Decimal("3")
    )
    yield
    app.dependency_overrides.pop(get_settings, None)


async def test_budget_shows_this_months_spend_against_the_limit(
    client: httpx.AsyncClient,
    test_sessions: async_sessionmaker[AsyncSession],
    three_dollar_limit: None,
) -> None:
    now = utc_now()
    async with test_sessions() as session:
        session.add_all(
            [
                logged_call(590_000, now),
                logged_call(2_000_000, datetime(2020, 1, 15, tzinfo=UTC)),
            ]
        )
        await session.commit()

    response = await client.get("/budget")

    assert response.status_code == 200
    assert response.json() == {
        "month": now.strftime("%Y-%m"),
        "spent_usd": "0.590000",
        "limit_usd": "3",
        "resets_on": next_month_start(now).date().isoformat(),
    }


async def test_a_month_without_calls_has_spent_nothing(
    client: httpx.AsyncClient, three_dollar_limit: None
) -> None:
    body = (await client.get("/budget")).json()

    assert (body["spent_usd"], body["limit_usd"]) == ("0.000000", "3")


async def test_december_resets_on_the_first_of_january(
    test_sessions: async_sessionmaker[AsyncSession],
) -> None:
    async with test_sessions() as session:
        session.add(logged_call(1_250, datetime(2026, 12, 2, 9, 0, tzinfo=UTC)))
        await session.commit()
        budget = await monthly_budget(
            session, Decimal("3"), now=datetime(2026, 12, 31, 23, 30, tzinfo=UTC)
        )

    assert (budget.month, budget.spent_usd, budget.limit_usd, budget.resets_on) == (
        "2026-12",
        Decimal("0.001250"),
        Decimal("3"),
        date(2027, 1, 1),
    )


def test_every_other_month_resets_on_the_first_of_the_next() -> None:
    assert next_month_start(datetime(2026, 11, 21, 17, 0, tzinfo=UTC)) == datetime(
        2026, 12, 1, tzinfo=UTC
    )
