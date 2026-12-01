"""Tests for character error rate calculation."""

import pytest

from scripts.cer import calculate_cer, edit_distance


def test_edit_distance_known_example():
    assert edit_distance("kitten", "sitting") == 3


def test_identical_text_has_zero_cer():
    assert calculate_cer("rice blast", "rice blast")["cer"] == 0


def test_one_character_error():
    report = calculate_cer("cat", "cut")
    assert report["edit_errors"] == 1
    assert report["cer_percent"] == 33.33


def test_empty_reference_is_rejected():
    with pytest.raises(ValueError, match="must not be empty"):
        calculate_cer("", "some text")
