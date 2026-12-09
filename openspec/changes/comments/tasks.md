# Tasks: Markdown to PDF/DOCX with Comment Extraction

## Phase 1: Core Setup and Configuration

### T-001: Create project structure
- **FR/NFR:** NFR-004
- **Estimate:** 2
- **Dependencies:** —

### T-002: Add pyproject.toml with dependencies
- **FR/NFR:** NFR-004
- **Estimate:** 2
- **Dependencies:** T-001

### T-003: Add requirements.txt with pinned versions
- **FR/NFR:** NFR-004
- **Estimate:** 1
- **Dependencies:** T-002

### T-004: Create .gitignore
- **FR/NFR:** NFR-004
- **Estimate:** 1
- **Dependencies:** T-001

### T-005: Implement config.py with YAML loader
- **FR/NFR:** FR-007, NFR-003
- **Estimate:** 3
- **Dependencies:** T-002

### T-006: Create default config.yaml
- **FR/NFR:** FR-007, NFR-003
- **Estimate:** 1
- **Dependencies:** T-005

### T-007: Write config unit tests
- **FR/NFR:** NFR-004
- **Estimate:** 3
- **Dependencies:** T-005

## Phase 2: PDF Generation

### T-008: Create commands/pdf.py with pandoc wrapper
- **FR/NFR:** FR-001
- **Estimate:** 3
- **Dependencies:** T-005

### T-009: Add Pandoc installation check
- **FR/NFR:** FR-001
- **Estimate:** 2
- **Dependencies:** T-008

### T-010: Add XeLaTeX installation check
- **FR/NFR:** FR-001
- **Estimate:** 2
- **Dependencies:** T-008

### T-011: Implement style.tex with minimalist design
- **FR/NFR:** FR-001, NFR-003
- **Estimate:** 3
- **Dependencies:** T-005

### T-012: Create generate.sh cross-platform script
- **FR/NFR:** FR-008, NFR-002
- **Estimate:** 3
- **Dependencies:** T-008

### T-013: Write PDF generation tests
- **FR/NFR:** NFR-004
- **Estimate:** 3
- **Dependencies:** T-008

## Phase 3: DOCX Generation

### T-014: Create commands/docx.py with python-docx
- **FR/NFR:** FR-002
- **Estimate:** 2
- **Dependencies:** T-005

### T-015: Implement heading hierarchy preservation
- **FR/NFR:** FR-002
- **Estimate:** 2
- **Dependencies:** T-014

### T-016: Write DOCX generation tests
- **FR/NFR:** NFR-004
- **Estimate:** 2
- **Dependencies:** T-014

## Phase 4: Comment Extraction

### T-017: Implement decode_pdf_string for UTF-16BE
- **FR/NFR:** FR-003, NFR-SEC-002
- **Estimate:** 2
- **Dependencies:** —

### T-018: Create commands/extract.py with PDF extraction
- **FR/NFR:** FR-003, NFR-SEC-001
- **TM Ref:** TM-01
- **Estimate:** 3
- **Dependencies:** T-017

### T-019: Implement DOCX comment extraction
- **FR/NFR:** FR-004
- **Estimate:** 3
- **Dependencies:** T-017

### T-020: Add graceful error handling (try/except)
- **FR/NFR:** FR-010, NFR-SEC-001, NFR-SEC-002
- **TM Ref:** TM-01, TM-02
- **Estimate:** 2
- **Dependencies:** T-018, T-019

### T-021: Implement unified comments aggregation
- **FR/NFR:** FR-006
- **Estimate:** 2
- **Dependencies:** T-018, T-019

### T-022: Write extraction unit tests
- **FR/NFR:** NFR-004
- **Estimate:** 3
- **Dependencies:** T-021

## Phase 5: Anchor-Based Rebinding

### T-023: Implement rebind_comments_to_md function
- **FR/NFR:** FR-005
- **Estimate:** 3
- **Dependencies:** T-021

### T-024: Add anchor exclusion for headers and images
- **FR/NFR:** FR-005
- **Estimate:** 2
- **Dependencies:** T-023

### T-025: Write rebinding unit tests
- **FR/NFR:** NFR-004
- **Estimate:** 2
- **Dependencies:** T-023

## Phase 6: CLI Interface

### T-026: Create cli.py with click group
- **FR/NFR:** FR-007, ADR-001
- **Estimate:** 2
- **Dependencies:** T-005

### T-027: Implement pdf_cmd subcommand
- **FR/NFR:** FR-001, FR-007
- **Estimate:** 2
- **Dependencies:** T-026, T-008

### T-028: Implement docx_cmd subcommand
- **FR/NFR:** FR-002, FR-007
- **Estimate:** 2
- **Dependencies:** T-026, T-014

### T-029: Implement extract subcommand
- **FR/NFR:** FR-003, FR-004, FR-006, FR-007, FR-010
- **Estimate:** 3
- **Dependencies:** T-026, T-021

### T-030: Add CLI help and --version
- **FR/NFR:** FR-007
- **Estimate:** 1
- **Dependencies:** T-026

### T-031: Write CLI unit tests
- **FR/NFR:** NFR-004
- **Estimate:** 2
- **Dependencies:** T-026

## Phase 7: GitHub Actions

### T-032: Create .github/workflows/process-comments.yml
- **FR/NFR:** FR-009
- **Estimate:** 3
- **Dependencies:** T-029

### T-033: Add PR file detection logic
- **FR/NFR:** FR-009
- **Estimate:** 2
- **Dependencies:** T-032

### T-034: Add PR comment creation
- **FR/NFR:** FR-009
- **Estimate:** 2
- **Dependencies:** T-032

### T-035: Filter LibreOffice temp files (~$.docx)
- **FR/NFR:** FR-009
- **Estimate:** 1
- **Dependencies:** T-032

## Phase 8: Documentation and Testing

### T-036: Write comprehensive README.md
- **FR/NFR:** NFR-005
- **Estimate:** 3
- **Dependencies:** T-031

### T-037: Add platform support table to README
- **FR/NFR:** NFR-005, NFR-002
- **Estimate:** 1
- **Dependencies:** T-036

### T-038: Add edge cases section to README
- **FR/NFR:** NFR-005
- **Estimate:** 2
- **Dependencies:** T-036

### T-039: Write E2E integration tests
- **FR/NFR:** NFR-004
- **Estimate:** 3
- **Dependencies:** T-031, T-021

### T-040: Write performance tests
- **FR/NFR:** NFR-001
- **Estimate:** 2
- **Dependencies:** T-021

### T-041: Write security tests
- **FR/NFR:** NFR-SEC-001, NFR-SEC-002, NFR-SEC-003
- **TM Ref:** TM-01, TM-02, TM-03
- **Estimate:** 3
- **Dependencies:** T-021

### T-042: Add MIT license
- **FR/NFR:** —
- **Estimate:** 1
- **Dependencies:** T-001

### T-043: Create proposal.md
- **FR/NFR:** —
- **Estimate:** 2
- **Dependencies:** —

### T-044: Create design.md with diagrams
- **FR/NFR:** —
- **Estimate:** 3
- **Dependencies:** —

### T-045: Create threat-model.md
- **FR/NFR:** —
- **Estimate:** 2
- **Dependencies:** T-044

### T-046: Create ADRs (001-004)
- **FR/NFR:** —
- **Estimate:** 3
- **Dependencies:** T-044, T-045

### T-047: Create specs/md-converter/spec.md
- **FR/NFR:** —
- **Estimate:** 3
- **Dependencies:** T-044

### T-048: Create test-specs/md-converter/tests.md
- **FR/NFR:** —
- **Estimate:** 3
- **Dependencies:** T-040, T-041

### T-049: Clean up root directory (move dev scripts to scripts/)
- **FR/NFR:** NFR-004
- **Estimate:** 1
- **Dependencies:** T-042

### T-050: Final validation — run all tests
- **FR/NFR:** NFR-004
- **Estimate:** 2
- **Dependencies:** T-049
