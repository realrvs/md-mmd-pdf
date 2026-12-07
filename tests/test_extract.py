"""Tests for extract_comments module."""

import pytest
from md_mmd_pdf.commands.extract import decode_pdf_string, extract_pdf_comments, extract_docx_comments


class TestDecodePdfString:
    """Test PDF string decoding."""

    def test_utf16be_with_bom(self):
        """Test decoding UTF-16BE string with BOM."""
        # "A" in UTF-16BE is 0041, with BOM FEFF
        result = decode_pdf_string("<FEFF0041>")
        assert result == "A"

    def test_utf16be_russian(self):
        """Test decoding Russian text."""
        # "Т" in UTF-16BE is 0422
        result = decode_pdf_string("<FEFF0422>")
        assert result == "Т"

    def test_plain_string(self):
        """Test plain string without encoding."""
        result = decode_pdf_string("plain text")
        assert result == "plain text"

    def test_empty_string(self):
        """Test empty string."""
        result = decode_pdf_string("")
        assert result == ""


class TestExtractPdfComments:
    """Test PDF comment extraction."""

    def test_pdf_file_not_found(self, tmp_path):
        """Test handling of non-existent PDF file."""
        pdf_file = tmp_path / "nonexistent.pdf"
        # Should raise an exception or return empty list
        with pytest.raises(Exception):
            extract_pdf_comments(str(pdf_file))


class TestExtractDocxComments:
    """Test DOCX comment extraction."""

    def test_docx_file_not_found(self, tmp_path):
        """Test handling of non-existent DOCX file."""
        docx_file = tmp_path / "nonexistent.docx"
        with pytest.raises(Exception):
            extract_docx_comments(str(docx_file))
