# Tests: empty line check
# Empty paragraphs and line breaks at either end of a text block; layout, media and preformatted text pass.

from app.checks.empty_lines import check_empty_lines
from app.pages import parse_html

PAGE_URL = "https://shop.test/"


def findings_for(body: str) -> list[tuple[str, str]]:
    page = parse_html(f"<html><body>{body}</body></html>", url=PAGE_URL)
    return [(finding.element, finding.evidence) for finding in check_empty_lines(page)]


def test_clean_text_block_passes() -> None:
    assert findings_for('<div class="rich-text"><p>Hello.</p><p>Goodbye.</p></div>') == []


def test_empty_paragraphs_at_the_end_are_counted() -> None:
    body = '<div class="rich-text"><p>We ship in 3 days.</p><p>&nbsp;</p><p><br></p></div>'

    assert findings_for(body) == [
        ("div.rich-text", '2 empty lines at the end, after "We ship in 3 days."')
    ]


def test_empty_paragraph_at_the_start_is_flagged() -> None:
    body = '<div class="rich-text"><p>&nbsp;</p><h2>Delivery</h2><p>Free over £30.</p></div>'

    assert findings_for(body) == [("div.rich-text", '1 empty line at the start, before "Delivery"')]


def test_both_ends_give_two_findings() -> None:
    body = "<div><p></p><p>Text.</p><p> </p></div>"

    assert [evidence.split(",")[0] for _, evidence in findings_for(body)] == [
        "1 empty line at the start",
        "1 empty line at the end",
    ]


def test_line_breaks_inside_a_paragraph() -> None:
    assert findings_for("<p><br>Open daily.</p>") == [
        ('p "Open daily."', '1 empty line at the start, before "Open daily."')
    ]
    assert findings_for("<p>Open daily.<br><br><br></p>") == [
        ('p "Open daily."', '2 empty lines at the end, after "Open daily."')
    ]


def test_one_trailing_break_after_text_shows_nothing_so_passes() -> None:
    assert findings_for("<p>12 Shape Street<br>London<br></p>") == []


def test_break_after_a_block_is_an_empty_line() -> None:
    assert findings_for("<div><p>Text.</p><br></div>") == [
        ("div", '1 empty line at the end, after "Text."')
    ]


def test_empty_elements_used_for_layout_pass() -> None:
    body = '<div><div class="spacer"></div><p>Text.</p><div id="map"></div><span></span></div>'

    assert findings_for(body) == []


def test_paragraph_holding_an_image_or_embed_is_not_empty() -> None:
    body = '<div><p>Text.</p><p><img src="a.png" alt="A"></p><p><iframe src="x"></iframe></p></div>'

    assert findings_for(body) == []


def test_paragraph_with_an_empty_link_is_left_to_the_link_check() -> None:
    assert findings_for('<div><p>Text.</p><p><a href="/shop"></a></p></div>') == []


def test_preformatted_text_is_left_alone() -> None:
    assert findings_for("<pre>\n<br>code<br><br></pre>") == []


def test_a_block_that_is_all_empty_is_reported_once_by_its_parent() -> None:
    body = '<div class="rich-text"><p>Text.</p><div><br><br></div></div>'

    assert findings_for(body) == [("div.rich-text", '1 empty line at the end, after "Text."')]


def test_finding_fields() -> None:
    page = parse_html("<body><div><p>Text.</p><p>&nbsp;</p></div></body>", url=PAGE_URL)

    finding = check_empty_lines(page)[0]
    assert (finding.page_url, finding.rule, finding.severity) == (PAGE_URL, "empty-lines", "medium")
    assert finding.suggested_fix == (
        "In the CMS editor, delete the empty lines at the end of this text."
    )
