# Tests: report export
# The HTML report groups findings by review status and gives approved findings a Done checkbox.

from datetime import UTC, datetime

from app.findings import FindingStatus, SavedFinding
from app.report import findings_html, report_filename
from app.runs import RunSummary


def report_finding(
    finding_id: int, status: FindingStatus, rule: str = "missing-alt"
) -> SavedFinding:
    return SavedFinding(
        id=finding_id,
        page_id=1,
        status=status,
        page_url="https://shop.test/",
        rule=rule,
        severity="low",
        element="img",
        evidence=f"evidence {finding_id}",
        suggested_fix="Add alt text.",
    )


def report_run() -> RunSummary:
    return RunSummary(
        id=7,
        sitemap_url="https://shop.test/sitemap.xml",
        status="finished",
        error=None,
        started_at=datetime(2026, 11, 22, tzinfo=UTC),
        finished_at=None,
        page_count=1,
        failed_count=0,
    )


def test_reports_list_approved_then_open_then_rejected() -> None:
    findings = [
        report_finding(1, "open"),
        report_finding(2, "rejected"),
        report_finding(3, "approved"),
        report_finding(4, "open"),
    ]

    page = findings_html(report_run(), findings)

    assert (
        page.index("approved-heading") < page.index("open-heading") < page.index("rejected-heading")
    )
    assert [page.index(f"evidence {n}") for n in (3, 1, 4, 2)] == sorted(
        page.index(f"evidence {n}") for n in (3, 1, 4, 2)
    )


def test_findings_in_a_group_are_listed_most_important_first() -> None:
    findings = [
        report_finding(1, "open", "meta-too-long"),
        report_finding(2, "open", "broken-link"),
        report_finding(3, "open", "unclear-heading"),
    ]

    page = findings_html(report_run(), findings)

    assert page.index("evidence 2") < page.index("evidence 3") < page.index("evidence 1")


def test_cards_show_the_rule_group_and_source_instead_of_severity() -> None:
    page = findings_html(report_run(), [report_finding(1, "open", "broken-link")])

    assert 'class="badge badge--links"' in page
    assert 'class="badge badge--code"' in page
    assert "badge--low" not in page


def test_stats_count_rejected_findings_even_when_they_are_left_out() -> None:
    findings = [report_finding(1, "open"), report_finding(2, "rejected")]

    page = findings_html(report_run(), findings, include_rejected=False)

    assert "rejected-heading" not in page
    assert "evidence 2" not in page
    assert (
        'Rejected</dt><dd class="stat-card__value">1</dd>'
        '<dd class="stat-card__detail">false alarm</dd>'
    ) in page
    assert '<dd class="stat-card__detail">of 2 findings</dd>' in page


def test_only_approved_findings_get_a_done_checkbox() -> None:
    findings = [
        report_finding(1, "approved"),
        report_finding(2, "approved"),
        report_finding(3, "open"),
    ]

    page = findings_html(report_run(), findings)

    assert page.count('type="checkbox"') == 2
    assert 'data-done="7-1"' in page
    assert 'data-done="7-2"' in page
    assert 'data-done="7-3"' not in page
    assert "0 of 2 done" in page


def test_a_report_without_approved_findings_has_no_done_count() -> None:
    page = findings_html(report_run(), [report_finding(1, "open")])

    assert 'type="checkbox"' not in page
    assert 'class="report__done"' not in page


def test_the_report_has_a_download_link_that_starts_hidden() -> None:
    page = findings_html(report_run(), [report_finding(1, "open")])

    assert 'href="?download=1" download data-download hidden' in page


def test_reports_are_named_and_dated_by_their_london_start_time() -> None:
    run = report_run().model_copy(update={"started_at": datetime(2026, 7, 1, 13, 5, tzinfo=UTC)})

    assert report_filename(run) == "report-2026-07-01.html"
    assert '<p class="report__meta">1 Jul 2026, 14:05</p>' in findings_html(run, [])


def test_report_heading_is_the_site_name_and_icon() -> None:
    page = findings_html(
        report_run(), [], site_name="Wildfell", favicon_url="https://shop.test/favicon.ico"
    )

    assert '<h1 class="report__title">Wildfell</h1>' in page
    assert '<img class="report__site-mark" src="https://shop.test/favicon.ico"' in page
    assert "Content QA Agent · Report" not in page


def test_report_heading_falls_back_to_the_host_and_a_globe() -> None:
    page = findings_html(report_run(), [])

    assert '<h1 class="report__title">shop.test</h1>' in page
    assert "report__site-mark--globe" in page


def test_report_uses_the_given_theme() -> None:
    assert '<html lang="en-GB" data-theme="light">' in findings_html(
        report_run(), [], theme="light"
    )
    assert '<html lang="en-GB" data-theme="dark">' in findings_html(report_run(), [], theme="dark")


def test_report_without_a_theme_follows_the_system_setting() -> None:
    page = findings_html(report_run(), [])

    assert '<html lang="en-GB">' in page
    assert ':root:not([data-theme="light"])' in page
