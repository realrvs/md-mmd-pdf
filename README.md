# md-mmd-pdf

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Pandoc](https://img.shields.io/badge/Pandoc-3.x-blue.svg)](https://pandoc.org/)
[![Python](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![PowerShell](https://img.shields.io/badge/PowerShell-5391FE.svg?logo=powershell&logoColor=white)](https://microsoft.com/powershell)
[![LaTeX](https://img.shields.io/badge/LaTeX-008080.svg?logo=latex&logoColor=white)](https://www.latex-project.org/)

Convert Markdown to PDF and DOCX with automatic comment extraction from annotations.

## Features

- **PDF generation** from Markdown via Pandoc and XeLaTeX
- **Minimalist styling** — Arial font, headers, page header, table of contents
- **DOCX generation** from Markdown with structure preservation
- **Comment extraction** from PDF annotations and DOCX comments
- **Author extraction** from both formats
- **Comment binding** to document text lines
- **Table generation** with comments and responses in Markdown format

## Structure

```
├── text.md                  # Source Markdown
├── text.pdf                 # Generated PDF
├── text_with_comments.md    # Markdown with comments
├── text_with_comments.docx  # DOCX with comments
├── images/                  # Images
├── comments/                # Comment files
│   ├── text1.pdf / text1.docx
│   ├── text2.pdf / text2.docx
│   ├── text3.docx           # LibreOffice comments
│   ├── unified.json         # Merged comments
│   └── text3_table.md       # Comment/response table
├── generate.sh              # Cross-platform PDF generation
├── generate-pdf.ps1         # PowerShell PDF generation
├── generate-docx.py         # DOCX generation script
├── process_comments.py      # Comment processing
├── style.tex                # LaTeX styling
├── pyproject.toml           # Python package configuration
└── README.md
```

## Quick Start

### Generate PDF

```bash
./generate.sh
# or with options
./generate.sh -i input.md -o output.pdf -s style.tex
```

### Generate DOCX

```bash
python generate-docx.py
```

### Extract Comments

```bash
md-mmd-pdf extract file1.pdf file2.docx -o comments.json
```

## Requirements

- Pandoc 3.x
- TinyTeX / MiKTeX (XeLaTeX)
- Python 3.12+ with libraries: `pymupdf`, `python-docx`

## Installation

```bash
pip install -e .
```

## Usage

```bash
# Generate PDF
md-mmd-pdf pdf -i document.md -o document.pdf

# Generate DOCX
md-mmd-pdf docx -i document.md -o document.docx

# Extract comments from files
md-mmd-pdf extract comments/*.pdf comments/*.docx -o result.json
```

## GitHub Actions

The project includes a GitHub Actions workflow that automatically processes PDF and DOCX files in pull requests. When you create a PR with comment files, the workflow:

1. Detects all PDF and DOCX files in the PR
2. Extracts comments and authors
3. Binds comments to document text
4. Creates a PR comment with a results table

## License

MIT
