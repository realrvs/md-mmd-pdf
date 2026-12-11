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
- **Threaded comment journal** — structured YAML-based discussion tracking
- **CI integration** — automatic PR comment extraction and posting

## Architecture

C4 model diagrams (3 levels):

### System Context (Level 1)

```plantuml
@startuml C4-System-Context
!theme plain
skinparam backgroundColor white
skinparam rectangle {
    BackgroundColor white
    BorderColor #333333
    BorderThickness 2
    RoundCorner 10
}
skinparam actor {
    BackgroundColor white
    BorderColor #333333
    BorderThickness 2
}
skinparam database {
    BackgroundColor #f1f8e9
    BorderColor #388e3c
    BorderThickness 2
}
skinparam component {
    BackgroundColor #e3f2fd
    BorderColor #1976d2
    BorderThickness 2
    RoundCorner 10
}
skinparam arrowColor #333333
skinparam linetype ortho

title C4 System Context Diagram - md-mmd-pdf

actor User as "Author / Reviewer" as U
rectangle "md-mmd-pdf\nComment & Document Pipeline" as SYSTEM

rel -right-> U "Reviews comments\nGenerates documents"
U -right-> SYSTEM "markdown, docx, yaml"

rectangle "Pandoc 3.x" as PANDOC
rectangle "GitHub API" as GITHUB
database "File System\n(DOCX, PDF, YAML,\nMarkdown, JSON, Lua)" as FS

rel -up-> PANDOC "Markdown -> DOCX/PDF"
rel -down-> GITHUB "Post PR comments"
rel -down-> FS "Read/Write files"

rel -right-> U "CLI: md-mmd-pdf\nSubcommands: pdf, docx,\nextract, import"
@enduml
```

### Containers (Level 2)

```plantuml
@startuml C4-Containers
!theme plain
skinparam backgroundColor white
skinparam rectangle {
    BackgroundColor white
    BorderColor #333333
    BorderThickness 2
    RoundCorner 10
}
skinparam actor {
    BackgroundColor white
    BorderColor #333333
    BorderThickness 2
}
skinparam database {
    BackgroundColor #f1f8e9
    BorderColor #388e3c
    BorderThickness 2
}
skinparam component {
    BackgroundColor #e3f2fd
    BorderColor #1976d2
    BorderThickness 2
    RoundCorner 10
}
skinparam arrowColor #333333
skinparam linetype ortho

title C4 Container Diagram - md-mmd-pdf

actor User as "Author /\nReviewer" as U

rectangle "CLI Layer\nPython/click" as CLI
database "Markdown\nSource" as MD
database "DOCX\nDocuments" as DOCX
database "YAML\n(threads.yaml)" as YAML
database "JSON\n(comments)" as JSON
database "Lua\nFilter" as LUA

rectangle "Pandoc 3.x" as PANDOC

U -right-> CLI "md-mmd-pdf\nextract, docx,\npdf, import"

CLI -down-> MD "text.md"
CLI -down-> DOCX "review.docx\nfinal.docx"
CLI -down-> YAML "comments/\nthreads.yaml"
CLI -down-> JSON "comments/\nunified.json"

CLI -right-> PANDOC "Markdown -> DOCX/PDF"

PANDOC -down-> DOCX "review.docx\n(with comments)"
PANDOC -down-> DOCX "final.docx\n(comments stripped)"

CLI -down-> LUA "strip-comments.lua"

@enduml
```

### Components (Level 3)

```plantuml
@startuml C4-Components
!theme plain
skinparam backgroundColor white
skinparam rectangle {
    BackgroundColor white
    BorderColor #333333
    BorderThickness 2
    RoundCorner 10
}
skinparam actor {
    BackgroundColor white
    BorderColor #333333
    BorderThickness 2
}
skinparam database {
    BackgroundColor #f1f8e9
    BorderColor #388e3c
    BorderThickness 2
}
skinparam component {
    BackgroundColor #e3f2fd
    BorderColor #1976d2
    BorderThickness 2
    RoundCorner 10
}
skinparam arrowColor #333333
skinparam linetype ortho

title C4 Component Diagram - docs-pipeline

actor User as "Author /\nReviewer" as U

rectangle "docs-pipeline" as PIPELINE

component "export_comments_to_md.py" as EXPORT
component "merge_comments.py" as MERGE
component "apply_comments.py" as APPLY
component "render_register.py" as RENDER
component "import_comments.py" as IMPORT

database "threads.yaml" as YAML
database "comments_export.md" as MD
database "comments_register.md" as REGISTER
database "document.docx" as DOCX
database "document_final.docx" as FINAL

U -right-> EXPORT "DOCX с комментариями"
EXPORT -down-> YAML "structured threads"
EXPORT -down-> MD "human-readable"

YAML -right-> MERGE "update + add entries"
MERGE -down-> YAML "updated threads"

YAML -down-> APPLY "apply to clean DOCX"
APPLY -right-> FINAL "DOCX с живыми\nкомментариями Word"

YAML -down-> RENDER "generate register"
RENDER -right-> REGISTER "Markdown journal"

IMPORT -down-> DOCX "reverse import\n[!COMMENT] blocks"

@enduml
```

## Structure

```
├── text.md                  # Source Markdown
├── text_with_comments.md    # Markdown with comments
├── text_with_comments.docx  # DOCX with comments
├── images/                  # Images + C4 diagrams
├── comments/                # Comment files
│   ├── threads.yaml         # Threaded comment journal (YAML)
│   ├── all_comments.json    # Aggregated comments
│   ├── extracted.json       # Raw PDF annotations
│   ├── unified.json         # Matched comments
│   └── *.docx               # Source DOCX files
├── scripts/                 # Pipeline scripts
│   ├── export_comments_to_md.py  # DOCX -> threads.yaml + MD
│   ├── merge_comments.py         # DOCX + threads.yaml -> update
│   ├── apply_comments.py         # threads.yaml -> DOCX with comments
│   ├── render_register.py        # threads.yaml -> register.md
│   ├── import_comments.py        # DOCX -> append [!COMMENT] to MD
│   └── validate_docx.py          # DOCX structure validation
├── md_mmd_pdf/              # Python package
│   ├── cli.py               # CLI entry point (click)
│   ├── config.py            # Configuration loader
│   └── commands/            # Command implementations
│       ├── docx.py          # DOCX generator
│       └── extract.py       # Comment extractor
├── openspec/                # OpenSpec change sets
│   ├── comments/            # Initial comment pipeline
│   ├── conversations/       # Comment markup + filtering
│   └── comment-register/    # Threaded discussion journal
├── tests/                   # Test suite
│   ├── test_build.py        # Build pipeline tests
│   ├── test_extract.py      # Comment extraction tests
│   ├── test_import.py       # Reverse import tests
│   ├── test_merge.py        # Merge algorithm tests
│   ├── test_e2e.py          # End-to-end pipeline test
│   └── test_full_cycle.py   # Full cycle with Word emulation
├── .github/workflows/       # GitHub Actions
│   ├── docs.yml             # Review + final DOCX build
│   └── process-comments.yml # PR comment extraction
├── config.yaml              # Project configuration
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

## Threaded Comment Pipeline

Structured YAML-based comment journal with merge, apply, and render:

```bash
# 1. Export comments from DOCX with comments
python scripts/export_comments_to_md.py \
    --docx review.docx \
    --yaml comments/threads.yaml

# 2. Merge additional comments from updated DOCX
python scripts/merge_comments.py \
    --docx review_updated.docx \
    --yaml comments/threads.yaml

# 3. Apply comments to clean DOCX
python scripts/apply_comments.py \
    --docx document.docx \
    --yaml comments/threads.yaml \
    --output document_final.docx

# 4. Generate comment register
python scripts/render_register.py \
    --yaml comments/threads.yaml \
    --output comments_register.md
```

## GitHub Actions

The project includes a GitHub Actions workflow that automatically processes DOCX files in pull requests. When you create a PR with comment files, the workflow:

1. Detects all DOCX files in the PR
2. Extracts comments and authors
3. Binds comments to document text
4. Creates a PR comment with a results table

## License

MIT
