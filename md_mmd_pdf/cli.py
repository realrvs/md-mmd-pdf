"""CLI interface for md-mmd-pdf."""

import click
import sys
from pathlib import Path

try:
    from md_mmd_pdf.commands import pdf, docx, extract
except ImportError:
    click.echo("Error: md_mmd_pdf package not installed. Run: pip install -e .")
    sys.exit(1)


@click.group()
def main():
    """Convert Markdown to PDF/DOCX with automatic comment extraction."""
    pass


@main.command()
@click.option("-i", "--input", default="text.md", help="Input Markdown file")
@click.option("-o", "--output", default="text.pdf", help="Output PDF file")
@click.option("-s", "--style", default=None, help="LaTeX style file")
def pdf_cmd(input, output, style):
    """Generate PDF from Markdown."""
    pdf.generate(input, output, style)


@main.command()
@click.option("-i", "--input", default="text.md", help="Input Markdown file")
@click.option("-o", "--output", default="text.docx", help="Output DOCX file")
def docx_cmd(input, output):
    """Generate DOCX from Markdown."""
    docx.generate(input, output)


@main.command()
@click.argument("files", nargs=-1, required=True)
@click.option("-o", "--output", default="comments.json", help="Output JSON file")
def extract(files, output):
    """Extract comments from PDF/DOCX files."""
    extract.run(list(files), output)


# Aliases
main.add_command(pdf_cmd, "pdf")
main.add_command(docx_cmd, "docx")
main.add_command(extract, "extract")


if __name__ == "__main__":
    main()
