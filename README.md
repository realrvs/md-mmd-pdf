# md-mmd-pdf

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Pandoc](https://img.shields.io/badge/Pandoc-3.x-blue.svg)](https://pandoc.org/)
[![Python](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![PowerShell](https://img.shields.io/badge/PowerShell-5391FE.svg?logo=powershell&logoColor=white)](https://microsoft.com/powershell)

Convert Markdown to DOCX with automatic comment extraction from DOCX annotations.

## Features

- **DOCX generation** from Markdown via Pandoc
- **Comment extraction** from DOCX comments
- **Author extraction** from comments
- **Comment binding** to document text lines
- **Table generation** with comments and responses in Markdown format
- **Live Word comments** — converting Markdown comments to real Word annotations

## Structure

```
├── text.md                  # Source Markdown
├── text_with_comments.md    # Markdown with comments
├── text_with_comments.docx  # DOCX with comments
├── images/                  # Images
├── comments/                # Comment files
│   ├── text1.docx
│   ├── text2.docx
│   ├── text3.docx           # LibreOffice comments
│   ├── unified.json         # Merged comments
│   └── text3_table.md       # Comment/response table
├── generate-docx.py         # DOCX generation script
├── pyproject.toml           # Python package configuration
└── README.md
```

## Quick Start

### Generate DOCX

```bash
python generate-docx.py
```

### Extract Comments

```bash
md-mmd-pdf extract file1.docx file2.docx -o comments.json
```

## Requirements

- Pandoc 3.x
- Python 3.12+ with libraries: `python-docx`

## Installation

```bash
pip install -e .
```

## Usage

```bash
# Generate DOCX
md-mmd-pdf docx -i document.md -o document.docx

# Extract comments from files
md-mmd-pdf extract comments/*.docx -o result.json
```

## Live Word Comments Pipeline

Generate real Word annotations from Markdown comments:

```bash
# 1. Create clean DOCX
python generate-docx.py

# 2. Export comments to Markdown (from existing DOCX)
python scripts/export_comments_to_md.py

# 3. Apply comments to clean DOCX
python scripts/apply_comments.py \
    --docx document.docx \
    --comments comments_export.md \
    --output document_final.docx
```

This creates **real Word bubbles** (comments) in the margins, not just text.

## GitHub Actions

The project includes a GitHub Actions workflow that automatically processes DOCX files in pull requests. When you create a PR with comment files, the workflow:

1. Detects all DOCX files in the PR
2. Extracts comments and authors
3. Binds comments to document text
4. Creates a PR comment with a results table

## License

MIT
