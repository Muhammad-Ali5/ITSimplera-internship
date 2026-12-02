"""Unit tests for OCR preprocessing and confidence handling."""

from __future__ import annotations

from unittest.mock import patch

import numpy as np
import pytest

from scripts.ocr_pipeline import preprocess_page, recognize_image


def test_preprocess_page_returns_binary_image(tmp_path):
    import fitz

    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text((72, 72), "Agricultural disease reference")
    image = preprocess_page(page, dpi=150)
    assert image.ndim == 2
    assert set(np.unique(image)).issubset({0, 255})
    pdf.close()


def test_recognize_image_flags_low_confidence():
    data = {"conf": ["20", "40", "-1"]}
    with patch("scripts.ocr_pipeline.pytesseract.image_to_data", return_value=data), patch(
        "scripts.ocr_pipeline.pytesseract.image_to_string", return_value="sample"
    ):
        text, confidence, review = recognize_image(np.zeros((10, 10), dtype=np.uint8))
    assert text == "sample"
    assert confidence == 30.0
    assert review is True


def test_recognize_image_accepts_confidence_at_threshold():
    data = {"conf": ["60", "80"]}
    with patch("scripts.ocr_pipeline.pytesseract.image_to_data", return_value=data), patch(
        "scripts.ocr_pipeline.pytesseract.image_to_string", return_value="valid text"
    ):
        _, confidence, review = recognize_image(
            np.zeros((10, 10), dtype=np.uint8), minimum_confidence=60
        )
    assert confidence == 70.0
    assert review is False


def test_invalid_dpi_is_rejected():
    import fitz

    doc = fitz.open()
    page = doc.new_page()
    with pytest.raises(ValueError, match="dpi"):
        preprocess_page(page, dpi=50)
    doc.close()
