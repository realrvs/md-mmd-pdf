"""Tests for CLI module."""

import pytest
from click.testing import CliRunner
from md_mmd_pdf.cli import main


class TestCLI:
    """Test CLI commands."""

    def test_help(self):
        """Test help command."""
        runner = CliRunner()
        result = runner.invoke(main, ["--help"])
        assert result.exit_code == 0
        assert "pdf" in result.output
        assert "docx" in result.output
        assert "extract" in result.output

    def test_pdf_help(self):
        """Test pdf subcommand help."""
        runner = CliRunner()
        result = runner.invoke(main, ["pdf", "--help"])
        assert result.exit_code == 0
        assert "--input" in result.output

    def test_docx_help(self):
        """Test docx subcommand help."""
        runner = CliRunner()
        result = runner.invoke(main, ["docx", "--help"])
        assert result.exit_code == 0

    def test_extract_help(self):
        """Test extract subcommand help."""
        runner = CliRunner()
        result = runner.invoke(main, ["extract", "--help"])
        assert result.exit_code == 0
