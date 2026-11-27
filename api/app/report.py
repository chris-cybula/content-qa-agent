# Report export
# Exports a run's findings as a standalone HTML page styled like the dashboard, in the app's light or dark theme
# (or the reader's system setting when none is given). Approved findings get a Done checkbox that the reader's
# browser remembers.

import html
import re
from decimal import Decimal
from typing import Literal
from urllib.parse import urljoin, urlsplit
from zoneinfo import ZoneInfo

from app.checks.ai_findings import AI_RULES
from app.findings import SavedFinding
from app.runs import RunSummary

RULE_NAMES = {
    "missing-alt": "Missing alt text",
    "alt-is-filename": "Alt text is a file name",
    "heading-order": "Heading order",
    "multiple-h1": "Multiple H1",
    "missing-h1": "Missing H1",
    "missing-meta-description": "Meta description missing",
    "meta-too-short": "Meta description too short",
    "meta-too-long": "Meta description too long",
    "vague-link-text": "Vague link text",
    "empty-link-text": "Empty link text",
    "broken-link": "Broken link",
    "off-brand-tone": "Off-brand tone",
    "weak-meta-description": "Weak meta description",
    "unclear-heading": "Unclear heading",
    "alt-mismatch": "Alt text doesn't match image",
    "empty-lines": "Empty lines",
}

RULE_CATEGORIES = {
    "missing-alt": "images",
    "alt-is-filename": "images",
    "alt-mismatch": "images",
    "heading-order": "headings",
    "multiple-h1": "headings",
    "missing-h1": "headings",
    "unclear-heading": "headings",
    "missing-meta-description": "meta",
    "meta-too-short": "meta",
    "meta-too-long": "meta",
    "weak-meta-description": "meta",
    "vague-link-text": "links",
    "empty-link-text": "links",
    "broken-link": "links",
    "off-brand-tone": "tone",
    "empty-lines": "layout",
}

CATEGORY_NAMES = {
    "images": "Images",
    "headings": "Headings",
    "meta": "Meta description",
    "links": "Links",
    "tone": "Brand tone",
    "layout": "Layout",
}

IMPORTANCE = (
    "broken-link",
    "empty-link-text",
    "missing-alt",
    "alt-mismatch",
    "missing-h1",
    "off-brand-tone",
    "missing-meta-description",
    "alt-is-filename",
    "heading-order",
    "multiple-h1",
    "empty-lines",
    "vague-link-text",
    "unclear-heading",
    "weak-meta-description",
    "meta-too-short",
    "meta-too-long",
)

STATUS_ORDER = ("approved", "open", "rejected")

LABELS = {
    "open": "Open",
    "approved": "Approved",
    "rejected": "Rejected",
}

BADGE_ICONS = {
    "download": "M12 3v12M17 10l-5 5-5-5M5 20h14",
    "approved": "M20 6 9 17l-5-5",
    "rejected": "M18 6 6 18M6 6l12 12",
    "code": "m16 18 6-6-6-6M8 6l-6 6 6 6",
    "external": "M21 9V3h-6M21 3 10 14M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6",
    "globe": "M3 12a9 9 0 1 0 18 0 9 9 0 1 0-18 0M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z",
    "ai": "m12 3 1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8zM19 16l.7 1.8 1.8.7-1.8.7L19 21l-.7-1.8-1.8-.7 1.8-.7z",
}

Theme = Literal["light", "dark"]

LONDON = ZoneInfo("Europe/London")

FONTS = (
    "https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600"
    "&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap"
)

LIGHT_TOKENS = """
  --color-bg-canvas: #f5f7f9; --color-bg-surface: #fff; --color-bg-subtle: #eef1f6;
  --color-border-default: #e1e6ed; --color-border-strong: #c9d1dc;
  --color-text-primary: #19212e; --color-text-secondary: #404b5c; --color-text-muted: #6b7788;
  --color-accent-default: #1d5fa8; --color-accent-soft: #e7f0fa;
  --color-images-text: #b4236f; --color-images-soft: #fcebf4;
  --color-headings-text: #855f00; --color-headings-soft: #fbf3d4;
  --color-meta-text: #4a7a0c; --color-meta-soft: #eef6dd;
  --color-links-text: #2457c5; --color-links-soft: #e8effc;
  --color-tone-text: #c2410c; --color-tone-soft: #fdeee6;
  --color-layout-text: #0e7490; --color-layout-soft: #e3f4f8;
  --color-low-text: #4b5768; --color-low-soft: #eef1f5; --color-low-dot: #8592a4;
  --color-success-text: #1b7343; --color-success-soft: #e4f4ea; --color-success-line: #b5dec5;
  color-scheme: light;
"""

DARK_TOKENS = """
  --color-bg-canvas: #0d121e; --color-bg-surface: #141b2a; --color-bg-subtle: #1a2233;
  --color-border-default: #26314a; --color-border-strong: #34415d;
  --color-text-primary: #e8edf4; --color-text-secondary: #b4bece; --color-text-muted: #8592a4;
  --color-accent-default: #66a2ee; --color-accent-soft: #16243c;
  --color-images-text: #f08cc0; --color-images-soft: #2d1624;
  --color-headings-text: #e3c05a; --color-headings-soft: #2a2310;
  --color-meta-text: #a6d466; --color-meta-soft: #1c2612;
  --color-links-text: #7fa8f5; --color-links-soft: #16213d;
  --color-tone-text: #f5996a; --color-tone-soft: #2e1b12;
  --color-layout-text: #5ccbe0; --color-layout-soft: #0f2429;
  --color-low-text: #aab4c3; --color-low-soft: #1e2738; --color-low-dot: #7d8aa0;
  --color-success-text: #6ccf98; --color-success-soft: #10281c; --color-success-line: #1e4a33;
  color-scheme: dark;
"""

STYLES = f"""
:root {{
  --font-ui: "IBM Plex Sans", system-ui, -apple-system, "Segoe UI", sans-serif;
  --font-code: "IBM Plex Mono", ui-monospace, "Cascadia Mono", monospace;
  --font-title: "Fraunces", georgia, serif;
{LIGHT_TOKENS}
}}
:root[data-theme="dark"] {{
{DARK_TOKENS}
}}
@media (prefers-color-scheme: dark) {{
  :root:not([data-theme="light"]) {{
{DARK_TOKENS}
  }}
}}
*, *::before, *::after {{ box-sizing: border-box; }}
.report {{ margin: 0; background: var(--color-bg-canvas); color: var(--color-text-primary);
  font-family: var(--font-ui); font-size: 0.875rem; line-height: 1.375rem; -webkit-font-smoothing: antialiased; }}
.report__page {{ display: grid; gap: 1.5rem; max-width: 69.5rem; margin: 0 auto; padding: 2.5rem 1.5rem 4rem; }}
.report__header {{ display: grid; gap: 0.375rem; min-width: 0; }}
.report__site {{ display: flex; align-items: center; gap: 0.75rem; min-width: 0; }}
.report__site-mark {{ display: block; flex-shrink: 0; width: 1.75rem; height: 1.75rem; border-radius: 0.375rem; }}
.report__site-mark--globe {{ color: var(--color-text-muted); }}
.report__title-row {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
  gap: 0.75rem 1.5rem; }}
.report__download {{ display: inline-flex; align-items: center; gap: 0.5rem; min-height: 2.25rem;
  padding: 0 0.875rem; border: 1px solid var(--color-border-strong); border-radius: 0.5rem;
  background: var(--color-bg-surface); color: var(--color-text-primary); font-size: 0.875rem; font-weight: 500;
  line-height: 1.25rem; text-decoration: none; }}
.report__download:hover {{ background: var(--color-bg-subtle); }}
.report__download[hidden] {{ display: none; }}
.report__download-icon {{ display: block; flex-shrink: 0; color: var(--color-text-muted); }}
.report__title {{ margin: 0; font-family: var(--font-title); font-size: 2rem; font-weight: 600;
  line-height: 2.5rem; letter-spacing: -0.005em; overflow-wrap: anywhere; }}
.report__meta {{ margin: 0; color: var(--color-text-muted); font-family: var(--font-code);
  font-size: 0.75rem; line-height: 1.125rem; overflow-wrap: anywhere; }}
.report__stats {{ display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 1rem; margin: 0; }}
.report__section {{ display: grid; gap: 1rem; }}
.report__heading {{ display: flex; align-items: baseline; gap: 0.5rem; margin: 0;
  font-size: 1.125rem; font-weight: 600; line-height: 1.625rem; }}
.report__count {{ color: var(--color-text-muted); font-size: 0.8125rem; font-weight: 400; line-height: 1.25rem; }}
.report__list {{ display: grid; gap: 1rem; margin: 0; padding: 0; list-style: none; }}
.report__empty {{ margin: 0; padding: 1.5rem; border: 1px dashed var(--color-border-strong);
  border-radius: 0.75rem; color: var(--color-text-secondary); text-align: center; }}
.stat-card {{ display: grid; align-content: start; gap: 0.25rem; min-width: 0; padding: 1rem;
  border: 1px solid var(--color-border-default); border-radius: 0.75rem; background: var(--color-bg-surface); }}
.stat-card__label {{ display: flex; align-items: center; gap: 0.375rem; margin: 0;
  color: var(--color-text-secondary); font-size: 0.8125rem; line-height: 1.25rem; }}
.stat-card__dot {{ width: 0.5rem; height: 0.5rem; border-radius: 999px; }}
.stat-card__dot--open {{ background: var(--color-accent-default); }}
.stat-card__dot--approved {{ background: var(--color-success-text); }}
.stat-card__dot--rejected {{ background: var(--color-low-dot); }}
.stat-card__value {{ margin: 0; overflow: hidden; color: var(--color-text-primary); font-family: var(--font-code);
  font-size: 1.5rem; font-weight: 500; line-height: 2rem; letter-spacing: -0.02em; text-overflow: ellipsis;
  white-space: nowrap; }}
.stat-card__detail {{ margin: 0; color: var(--color-text-muted); font-size: 0.8125rem; line-height: 1.25rem; }}
.finding-card {{ display: grid; gap: 0.875rem; padding: 1.25rem; border: 1px solid var(--color-border-default);
  border-radius: 0.75rem; background: var(--color-bg-surface); break-inside: avoid; }}
.finding-card--approved {{ border-color: var(--color-success-line); }}
.finding-card__header {{ display: flex; align-items: center; gap: 0.625rem; }}
.finding-card__rule {{ flex: 1; min-width: 0; margin: 0; font-size: 0.9375rem; font-weight: 600;
  line-height: 1.375rem; }}
.finding-card__meta {{ display: flex; flex-wrap: wrap; align-items: center; gap: 0.25rem 0.5rem; margin: 0;
  font-family: var(--font-code); font-size: 0.75rem; line-height: 1.125rem; }}
.finding-card__page {{ display: inline-flex; align-items: center; gap: 0.375rem; min-width: 0; color: var(--color-accent-default); text-decoration: none;
  overflow-wrap: anywhere; }}
.finding-card__page:hover {{ text-decoration: underline; }}
.finding-card__meta-icon {{ display: block; flex-shrink: 0; }}
.finding-card__element {{ flex: 1; min-width: 0; color: var(--color-text-muted); overflow-wrap: anywhere; }}
.finding-card__evidence {{ display: grid; gap: 0.25rem; padding: 0.625rem 0.75rem; border-radius: 0.5rem;
  background: var(--color-bg-subtle); }}
.finding-card__overline {{ margin: 0; color: var(--color-text-muted); font-size: 0.6875rem; font-weight: 600;
  line-height: 1rem; letter-spacing: 0.08em; text-transform: uppercase; }}
.finding-card__evidence-text {{ margin: 0; color: var(--color-text-secondary); font-family: var(--font-code);
  font-size: 0.8125rem; line-height: 1.25rem; overflow-wrap: anywhere; white-space: pre-wrap; }}
.finding-card__bottom {{ display: flex; align-items: flex-end; gap: 1rem; }}
.finding-card__fix {{ display: grid; flex: 1; gap: 0.25rem; min-width: 0; }}
.finding-card__footer {{ display: flex; flex-shrink: 0; align-items: center; gap: 0.75rem; }}
.finding-card__done {{ display: inline-flex; align-items: center; gap: 0.375rem; padding: 0.25rem 0.625rem;
  border: 1px solid var(--color-border-strong); border-radius: 999px; color: var(--color-text-secondary);
  font-size: 0.75rem; font-weight: 500; line-height: 1rem; cursor: pointer; }}
.finding-card__done:hover {{ color: var(--color-text-primary); }}
.finding-card__done-input {{ width: 0.875rem; height: 0.875rem; margin: 0; accent-color: var(--color-success-text);
  cursor: pointer; }}
.finding-card--done {{ border-color: var(--color-success-line); background: var(--color-success-soft); }}
.finding-card--done .finding-card__evidence {{
  background: color-mix(in srgb, var(--color-success-line) 45%, var(--color-success-soft)); }}
.finding-card--done .finding-card__done {{ border-color: var(--color-success-line);
  background: var(--color-success-soft); color: var(--color-success-text); }}
.finding-card--done .finding-card__fix-text {{ color: var(--color-text-muted); }}
.report__done {{ color: var(--color-success-text); font-size: 0.8125rem; font-weight: 500; line-height: 1.25rem; }}
.finding-card__fix-text {{ margin: 0; overflow-wrap: anywhere; }}
.badge {{ display: inline-flex; flex-shrink: 0; align-items: center; gap: 0.25rem; padding: 0.125rem 0.5rem;
  border-radius: 999px; font-size: 0.75rem; font-weight: 500; line-height: 1rem; white-space: nowrap; }}
.badge__icon {{ display: block; flex-shrink: 0; margin-left: -0.125rem; }}
.badge__dot {{ width: 0.375rem; height: 0.375rem; border-radius: 999px; background: currentcolor; }}
.badge__dot--open {{ background: var(--color-accent-default); }}
.badge--images {{ background: var(--color-images-soft); color: var(--color-images-text); }}
.badge--headings {{ background: var(--color-headings-soft); color: var(--color-headings-text); }}
.badge--meta {{ background: var(--color-meta-soft); color: var(--color-meta-text); }}
.badge--links {{ background: var(--color-links-soft); color: var(--color-links-text); }}
.badge--tone {{ background: var(--color-tone-soft); color: var(--color-tone-text); }}
.badge--layout {{ background: var(--color-layout-soft); color: var(--color-layout-text); }}
.badge--rejected {{ background: var(--color-low-soft); color: var(--color-low-text); }}
.badge--code, .badge--ai {{ background: var(--color-bg-subtle); color: var(--color-text-primary); }}
.badge--open {{ background: var(--color-accent-soft); color: var(--color-accent-default); }}
.badge--approved {{ background: var(--color-success-soft); color: var(--color-success-text); }}
@media (width < 48rem) {{
  .report__page {{ gap: 1.25rem; padding: 1.5rem 1rem 3rem; }}
  .report__title {{ font-size: 1.625rem; line-height: 2rem; }}
  .report__site {{ gap: 0.625rem; }}
  .report__site-mark {{ width: 1.5rem; height: 1.5rem; }}
  .report__stats {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.5rem; }}
  .report__list {{ gap: 0.75rem; }}
  .finding-card {{ padding: 1rem; }}
  .finding-card__bottom {{ flex-direction: column; align-items: stretch; gap: 0.75rem; }}
  .finding-card__footer {{ justify-content: space-between; }}
}}
@media (48rem <= width < 64rem) {{
  .report__stats {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
}}
@media print {{
  .report {{ background: #fff; }}
  .report__download {{ display: none; }}
  .report__page {{ padding: 0; }}
}}
"""


SCRIPT = """
(() => {
  const download = document.querySelector("[data-download]");
  if (download && location.protocol !== "file:") {
    download.hidden = false;
  }
  const boxes = [...document.querySelectorAll("[data-done]")];
  const counter = document.querySelector("[data-done-count]");
  const read = (key) => {
    try {
      return localStorage.getItem("content-qa-done-" + key) === "1";
    } catch {
      return false;
    }
  };
  const write = (key, done) => {
    try {
      if (done) {
        localStorage.setItem("content-qa-done-" + key, "1");
      } else {
        localStorage.removeItem("content-qa-done-" + key);
      }
    } catch {}
  };
  const show = (box) => {
    const card = box.closest("[data-finding]");
    card.dataset.state = box.checked ? "done" : "todo";
    card.classList.toggle("finding-card--done", box.checked);
  };
  const count = () => {
    if (counter) {
      const done = boxes.filter((box) => box.checked).length;
      counter.textContent = done + " of " + counter.dataset.total + " done";
    }
  };
  boxes.forEach((box) => {
    box.checked = read(box.dataset.done);
    show(box);
    box.addEventListener("change", () => {
      write(box.dataset.done, box.checked);
      show(box);
      count();
    });
  });
  count();
})();
"""


def report_filename(run: RunSummary) -> str:
    return f"report-{run.started_at.astimezone(LONDON):%Y-%m-%d}.html"


def plural(count: int, word: str) -> str:
    return f"{count} {word if count == 1 else word + 's'}"


def without_html(path: str) -> str:
    trimmed = re.sub(r"(/index)?\.html(?=[?#]|$)", "", path)
    return f"/{trimmed}" if trimmed == "" or trimmed.startswith("?") else trimmed


def site_root(sitemap_url: str) -> str:
    return urlsplit(urljoin(sitemap_url, ".")).path


def site_path(url: str, sitemap_url: str) -> str:
    parts = urlsplit(url)
    path = f"{parts.path}?{parts.query}" if parts.query else parts.path
    root = site_root(sitemap_url)
    from_root = without_html(f"/{path[len(root) :]}" if path.startswith(root) else path)
    return "Homepage" if from_root == "/" else from_root


def site_element(element: str, sitemap_url: str) -> str:
    root = site_root(sitemap_url)
    from_root = element if root == "/" else element.replace(f" {root}", " /")
    paths = re.sub(
        r" (/[^\s\"?#]*\.html)", lambda match: f" {without_html(match.group(1))}", from_root
    )
    return re.sub(r" /(?=\s|$)", " Homepage", paths)


def icon_html(name: str, size: int, css_class: str) -> str:
    return (
        f'<svg class="{css_class}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true"><path d="{BADGE_ICONS[name]}"/></svg>'
    )


def badge_html(kind: str, label: str, element: str = "") -> str:
    marker = f'<span class="badge__dot badge__dot--{kind}" aria-hidden="true"></span>'
    if kind in BADGE_ICONS:
        marker = icon_html(kind, 12, "badge__icon")
    extra = f" {element}" if element else ""
    return f'<span class="badge badge--{kind}{extra}">{marker}{html.escape(label)}</span>'


def importance(rule: str) -> int:
    return IMPORTANCE.index(rule) if rule in IMPORTANCE else len(IMPORTANCE)


def format_cost(usd: Decimal) -> str:
    return "$0" if usd == 0 else f"${usd:.4f}"


def format_duration(ms: int) -> str:
    if ms <= 0:
        return "—"
    seconds = ms / 1000
    if seconds < 60:
        return f"{seconds:.1f} s"
    return f"{int(seconds // 60)} min {round(seconds % 60)} s"


def run_duration_ms(run: RunSummary) -> int:
    crawl = (
        max(0, int((run.finished_at - run.started_at).total_seconds() * 1000))
        if run.finished_at
        else 0
    )
    return crawl + run.ai_duration_ms


def stat_html(label: str, value: str | int, detail: str, dot: str | None = None) -> str:
    marker = (
        f'<span class="stat-card__dot stat-card__dot--{dot}" aria-hidden="true"></span>'
        if dot
        else ""
    )
    return (
        f'<div class="stat-card"><dt class="stat-card__label">{marker}{label}</dt>'
        f'<dd class="stat-card__value">{value}</dd>'
        f'<dd class="stat-card__detail">{html.escape(detail)}</dd></div>'
    )


def stats_html(run: RunSummary, findings: list[SavedFinding]) -> str:
    counts = dict.fromkeys(STATUS_ORDER, 0)
    for finding in findings:
        counts[finding.status] += 1
    claude_time = (
        f"AI {format_duration(run.ai_duration_ms)}" if run.ai_duration_ms > 0 else "No AI time"
    )
    return (
        stat_html("Pages", run.page_count, f"{run.failed_count} failed")
        + stat_html("Open", counts["open"], f"of {plural(len(findings), 'finding')}", "open")
        + stat_html(
            "Approved",
            counts["approved"],
            "real problem" if counts["approved"] == 1 else "real problems",
            "approved",
        )
        + stat_html(
            "Rejected",
            counts["rejected"],
            "false alarm" if counts["rejected"] == 1 else "false alarms",
            "rejected",
        )
        + stat_html("AI cost", format_cost(run.cost_usd), plural(run.claude_calls, "AI call"))
        + stat_html("Duration", format_duration(run_duration_ms(run)), claude_time)
    )


def done_html(run_id: int, finding_id: int) -> str:
    return (
        '<label class="finding-card__done">'
        f'<input class="finding-card__done-input" type="checkbox" data-done="{run_id}-{finding_id}">'
        "Done</label>"
    )


def finding_card_html(finding: SavedFinding, sitemap_url: str, run_id: int) -> str:
    source = ("ai", "AI") if finding.rule in AI_RULES else ("code", "Code")
    rule = html.escape(RULE_NAMES.get(finding.rule, finding.rule))
    page_url = html.escape(finding.page_url)
    page = html.escape(site_path(finding.page_url, sitemap_url))
    element = html.escape(site_element(finding.element, sitemap_url))
    done = done_html(run_id, finding.id) if finding.status == "approved" else ""
    category = RULE_CATEGORIES.get(finding.rule)
    category_badge = badge_html(category, CATEGORY_NAMES[category]) if category else ""
    return (
        f'<li class="finding-card finding-card--{finding.status}" data-finding>'
        f'<div class="finding-card__header">{category_badge}'
        f'<h3 class="finding-card__rule">{rule}</h3>{badge_html(*source)}</div>'
        f'<p class="finding-card__meta"><a class="finding-card__page" href="{page_url}" target="_blank" '
        f'rel="noopener noreferrer">{icon_html("external", 14, "finding-card__meta-icon")}{page}</a><span class="finding-card__element">{element}</span></p>'
        '<div class="finding-card__evidence"><p class="finding-card__overline">Evidence</p>'
        f'<p class="finding-card__evidence-text">{html.escape(finding.evidence)}</p></div>'
        '<div class="finding-card__bottom"><div class="finding-card__fix">'
        '<p class="finding-card__overline">Suggested fix</p>'
        f'<p class="finding-card__fix-text">{html.escape(finding.suggested_fix)}</p></div>'
        f'<div class="finding-card__footer">'
        f"{badge_html(finding.status, LABELS[finding.status])}{done}</div></div></li>"
    )


def status_group_html(
    status: str, findings: list[SavedFinding], sitemap_url: str, run_id: int
) -> str:
    group = sorted(
        (finding for finding in findings if finding.status == status),
        key=lambda finding: importance(finding.rule),
    )
    if not group:
        return ""
    cards = "".join(finding_card_html(finding, sitemap_url, run_id) for finding in group)
    done_count = (
        f' <span class="report__done" data-done-count data-total="{len(group)}">'
        f"0 of {len(group)} done</span>"
        if status == "approved"
        else ""
    )
    return (
        f'<section class="report__section" aria-labelledby="{status}-heading">'
        f'<h2 class="report__heading" id="{status}-heading">{LABELS[status]}'
        f' <span class="report__count">{plural(len(group), "finding")}</span>{done_count}</h2>'
        f'<ol class="report__list">{cards}</ol></section>'
    )


def site_mark_html(favicon_url: str | None) -> str:
    if favicon_url:
        return f'<img class="report__site-mark" src="{html.escape(favicon_url)}" width="28" height="28" alt="">'
    return icon_html("globe", 28, "report__site-mark report__site-mark--globe")


def findings_html(
    run: RunSummary,
    findings: list[SavedFinding],
    include_rejected: bool = True,
    theme: Theme | None = None,
    site_name: str | None = None,
    favicon_url: str | None = None,
) -> str:
    started = run.started_at.astimezone(LONDON)
    date = f"{started.day} {started:%b %Y, %H:%M}"
    name = html.escape(site_name or urlsplit(run.sitemap_url).netloc)
    theme_attr = f' data-theme="{theme}"' if theme else ""
    stats = stats_html(run, findings)

    shown = [finding for finding in findings if include_rejected or finding.status != "rejected"]
    groups = "".join(
        status_group_html(status, shown, run.sitemap_url, run.id) for status in STATUS_ORDER
    )
    body = groups or (
        '<section class="report__section"><p class="report__empty">'
        "No findings. Every checked page passed.</p></section>"
    )

    return (
        f'<!doctype html><html lang="en-GB"{theme_attr}><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{name} · {date} · Content QA report</title>"
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        f'<link rel="stylesheet" href="{html.escape(FONTS)}">'
        f"<style>{STYLES}</style></head>"
        '<body class="report"><main class="report__page">'
        '<header class="report__header">'
        f'<div class="report__title-row"><div class="report__site">{site_mark_html(favicon_url)}'
        f'<h1 class="report__title">{name}</h1></div>'
        '<a class="report__download" href="?download=1" download data-download hidden>'
        f"{icon_html('download', 16, 'report__download-icon')}Download report</a></div>"
        f'<p class="report__meta">{date}</p></header>'
        f'<dl class="report__stats">{stats}</dl>'
        f"{body}"
        f"</main><script>{SCRIPT}</script></body></html>"
    )
