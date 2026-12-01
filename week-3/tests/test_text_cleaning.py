"""Tests for Unicode and page-margin cleanup."""

from scripts.text_cleaning import clean_text, remove_repeated_margins


def test_clean_text_joins_hyphenated_line_break():
    assert clean_text("agricul-\nture") == "agriculture"


def test_clean_text_normalizes_urdu_kaf_and_yeh():
    assert clean_text("\u0643\u064a") == "\u06a9\u06cc"


def test_repeated_page_header_is_removed():
    records = [
        {"extracted_text": "Government Report\nPage one content"},
        {"extracted_text": "Government Report\nPage two content"},
    ]
    cleaned = remove_repeated_margins(records)
    assert all("Government Report" not in item["extracted_text"] for item in cleaned)
    assert cleaned[0]["extracted_text"] == "Page one content"
