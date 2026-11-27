# Empty line check
# Empty paragraphs or line breaks an editor left at the start or end of a text block, which add gaps the
# design didn't plan for.

from app.checks.finding import FindingData, shorten
from app.pages import EmptyLines, PageData


def lines_word(count: int) -> str:
    return "1 empty line" if count == 1 else f"{count} empty lines"


def describe_place(empty: EmptyLines) -> str:
    if empty.position == "start":
        return f'before "{shorten(empty.nearby)}"'
    return f'after "{shorten(empty.nearby)}"'


def check_empty_lines(page: PageData) -> list[FindingData]:
    return [
        FindingData(
            page_url=page.url,
            rule="empty-lines",
            severity="medium",
            element=empty.container,
            evidence=f"{lines_word(empty.count)} at the {empty.position}, {describe_place(empty)}",
            suggested_fix=(
                f"In the CMS editor, delete the empty lines at the {empty.position} of this text."
            ),
        )
        for empty in page.empty_lines
    ]
