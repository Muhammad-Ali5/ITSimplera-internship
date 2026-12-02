"""Tests for table Markdown rendering."""

from scripts.table_extract import to_markdown


def test_table_is_rendered_as_markdown():
    table = {
        "source_file": "guide.pdf",
        "page_number": 3,
        "table_number": 1,
        "rows": [["Disease", "Treatment"], ["Blast", "Use approved guidance"]],
    }
    markdown = to_markdown(table)
    assert "| Disease | Treatment |" in markdown
    assert "| Blast | Use approved guidance |" in markdown


def test_short_rows_are_padded():
    table = {
        "source_file": "guide.pdf",
        "page_number": 1,
        "table_number": 1,
        "rows": [["A", "B"], ["one"]],
    }
    assert "| one |  |" in to_markdown(table)
