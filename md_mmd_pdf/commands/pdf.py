"""Generate PDF from Markdown using pandoc."""

import subprocess
import sys
from pathlib import Path


def generate(md_path: str, pdf_path: str, style_path: str = None) -> None:
    """Generate PDF from Markdown file."""
    md_file = Path(md_path)
    pdf_file = Path(pdf_path)

    if not md_file.exists():
        print(f"Error: Markdown file '{md_path}' not found")
        sys.exit(1)

    # Check pandoc
    try:
        subprocess.run(["pandoc", "--version"], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Error: pandoc not found. Install it first.")
        sys.exit(1)

    # Check xelatex
    try:
        subprocess.run(["xelatex", "--version"], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Error: xelatex not found. Install TinyTeX or MiKTeX.")
        sys.exit(1)

    # Build pandoc command
    cmd = [
        "pandoc",
        str(md_file),
        "-o", str(pdf_file),
        "--pdf-engine=xelatex",
        "--standalone",
        "--toc",
        "-N",
        "-V", "mainfont=Arial",
        "-V", "fontsize=12pt",
        "-V", "papersize=a4",
        "-V", "geometry:top=25mm",
        "-V", "geometry:bottom=25mm",
        "-V", "geometry:left=20mm",
        "-V", "geometry:right=20mm",
        "-V", "colorlinks=true",
        "-V", "linkcolor=blue",
        "-V", "urlcolor=blue",
    ]

    if style_path:
        cmd.extend(["--include-in-header", style_path])

    print(f"Generating PDF from: {md_path}")
    result = subprocess.run(cmd)

    if result.returncode == 0:
        print(f"PDF created: {pdf_path}")
    else:
        print(f"Error generating PDF (exit code: {result.returncode})")
        sys.exit(1)
