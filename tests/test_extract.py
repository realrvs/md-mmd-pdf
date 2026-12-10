"""Tests for extract_comments module."""

import pytest
from md_mmd_pdf.commands.extract import decode_pdf_string, extract_pdf_comments, extract_docx_comments


class TestDecodePdfString:
    """Test PDF string decoding."""

    def test_utf16be_with_bom(self):
        """Test decoding UTF-16BE string with BOM."""
        result = decode_pdf_string("<FEFF0041>")
        assert result == "A"

    def test_utf16be_russian(self):
        """Test decoding Russian text."""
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
        with pytest.raises(Exception):
            extract_pdf_comments(str(pdf_file))

    def test_pdf_without_annotations(self, tmp_path):
        """Test PDF without annotations returns empty list."""
        import pymupdf
        pdf_file = tmp_path / "empty.pdf"
        doc = pymupdf.open()
        doc.new_page()
        doc.save(str(pdf_file))
        doc.close()

        comments = extract_pdf_comments(str(pdf_file))
        assert comments == []

    def test_pdf_with_annotations(self):
        """Test extraction from PDF with annotations."""
        import pymupdf
        pdf_file = "test-comments/test1.pdf"
        comments = extract_pdf_comments(pdf_file)
        assert len(comments) > 0
        assert "content" in comments[0]
        assert "author" in comments[0]
        assert len(comments[0]["author"]) > 0


class TestExtractDocxComments:
    """Test DOCX comment extraction."""

    def test_docx_file_not_found(self, tmp_path):
        """Test handling of non-existent DOCX file."""
        docx_file = tmp_path / "nonexistent.docx"
        with pytest.raises(Exception):
            extract_docx_comments(str(docx_file))

    def test_docx_without_comments(self, tmp_path):
        """Test DOCX without comments returns empty list."""
        from docx import Document
        docx_file = tmp_path / "empty.docx"
        doc = Document()
        doc.add_paragraph("Test text")
        doc.save(str(docx_file))

        comments = extract_docx_comments(str(docx_file))
        assert comments == []

    def test_docx_with_comments(self):
        """Test extraction from DOCX with comments."""
        docx_file = "test-comments/test1.docx"
        comments = extract_docx_comments(docx_file)
        assert len(comments) > 0
        assert "text" in comments[0]
        assert "author" in comments[0]
        assert "bound_to" in comments[0]
