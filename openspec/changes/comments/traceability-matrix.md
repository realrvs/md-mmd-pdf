# Traceability Matrix: md-mmd-pdf

> Матрица охватывает два пайплайна:
> 1. **md-converter** — Markdown → PDF/DOCX + извлечение аннотаций
> 2. **docs-pipeline** — Markdown ↔ DOCX (двусторонний workflow комментариев)


## Summary

| ID | Тип | Spec § | TM § | ADR | API Endpoint | Task IDs | Test IDs | Verify Method |
|----|-----|--------|------|-----|-------------|----------|----------|---------------|
| FR-001 | Functional | §FR-001 | — | — | — | T-008, T-009, T-010, T-011, T-013 | TC-001, TC-002, TC-003 | E2E test + manual verify |
| FR-002 | Functional | §FR-002 | — | — | — | T-014, T-015, T-016 | TC-004 | E2E test |
| FR-003 | Functional | §FR-003 | — | — | — | T-017, T-018, T-022 | TC-005, TC-006 | Unit test + manual verify |
| FR-004 | Functional | §FR-004 | — | — | — | T-019, T-022 | TC-007, TC-008 | Unit test |
| FR-005 | Functional | §FR-005 | — | ADR-002 | — | T-023, T-024, T-025 | TC-009, TC-010 | Unit test |
| FR-006 | Functional | §FR-006 | — | — | — | T-021, T-022 | TC-011 | Integration test |
| FR-007 | Functional | §FR-007 | — | ADR-001, ADR-004 | — | T-005, T-006, T-026, T-027, T-028, T-029, T-030, T-031 | TC-014, TC-015, TC-016 | Unit test |
| FR-008 | Functional | §FR-008 | — | — | — | T-012 | TC-INT-002 | E2E test |
| FR-009 | Functional | §FR-009 | — | — | — | T-032, T-033, T-034, T-035 | TC-INT-001 | GitHub Actions run |
| FR-010 | Functional | §FR-010 | — | ADR-003 | — | T-020, T-029 | TC-012, TC-013 | Unit test |
| NFR-001 | Non-Functional | §NFR-001 | — | — | — | T-040 | TC-PERF-001, TC-PERF-002 | Performance test |
| NFR-002 | Non-Functional | §NFR-002 | — | — | — | T-012, T-036 | TC-INT-002 | Cross-platform test |
| NFR-003 | Non-Functional | §NFR-003 | — | ADR-004 | — | T-005, T-006, T-026 | TC-014, TC-015, TC-016 | Unit test |
| NFR-004 | Non-Functional | §NFR-004 | — | — | — | T-001, T-002, T-003, T-004, T-007, T-013, T-016, T-022, T-025, T-031, T-039, T-040, T-041, T-049, T-050 | TC-001–TC-016, TC-PERF-001, TC-PERF-002, TC-SEC-001–TC-SEC-004, TC-INT-001, TC-INT-002 | pytest -v |
| NFR-SEC-001 | Security | §NFR-SEC-001 | TM-01 | ADR-003 | — | T-018, T-020, T-041 | TC-SEC-001 | Security test |
| NFR-SEC-002 | Security | §NFR-SEC-002 | TM-02 | ADR-003 | — | T-017, T-019, T-020, T-041 | TC-SEC-002, TC-SEC-004 | Security test |
| NFR-SEC-003 | Security | §NFR-SEC-003 | TM-03 | — | — | T-041 | TC-SEC-003 | Network monitoring test |
| TM-01 | Threat | — | §TM-01 | ADR-003 | — | T-018, T-020, T-041 | TC-SEC-001 | Malformed PDF test |
| TM-02 | Threat | — | §TM-02 | ADR-003 | — | T-019, T-020, T-041 | TC-SEC-002 | Malformed DOCX test |
| TM-03 | Threat | — | §TM-03 | — | — | T-041 | TC-SEC-003 | Network monitoring test |

## Verification Methods

| Test ID | Type | Verify Method |
|---------|------|---------------|
| TC-001 | Functional | E2E test + manual verify PDF output |
| TC-002 | Functional | E2E test + manual verify custom styles |
| TC-003 | Functional | Unit test (mock subprocess) |
| TC-004 | Functional | E2E test + manual verify DOCX structure |
| TC-005 | Functional | Unit test + manual verify JSON output |
| TC-006 | Functional | Unit test + verify empty JSON |
| TC-007 | Functional | Unit test + manual verify JSON output |
| TC-008 | Functional | Unit test + verify empty JSON |
| TC-009 | Functional | Unit test + verify line_number and rebound |
| TC-010 | Functional | Unit test + verify null line_number |
| TC-011 | Functional | Integration test + verify unified JSON |
| TC-012 | Functional | Unit test + verify empty JSON |
| TC-013 | Functional | Unit test + verify warning message |
| TC-014 | Functional | Unit test + verify config loading |
| TC-015 | Functional | Unit test + verify CLI override |
| TC-016 | Functional | Unit test + verify custom config path |
| TC-017 | Integration | GitHub Actions run + verify PR comment |
| TC-PERF-001 | Performance | Time measurement (≤ 3s) |
| TC-PERF-002 | Performance | Time measurement (≤ 10s) |
| TC-SEC-001 | Security | Malformed PDF test + verify no crash |
| TC-SEC-002 | Security | Malformed DOCX test + verify no crash |
| TC-SEC-003 | Security | Network monitoring (0 connections) |
| TC-SEC-004 | Security | UTF-16BE decode test + verify Cyrillic |
| TC-INT-001 | E2E | Full pipeline test |
| TC-INT-002 | Integration | Config + CLI override test |

## Definition of Done Checklist

- [x] Все FR покрыты ≥1 Task и ≥1 Test
- [x] Все NFR покрыты ≥1 Task, ≥1 Test и ≥1 Verify Method
- [x] Все NFR-SEC покрывают ≥1 TM-NNN и имеют Security-тест
- [x] Все TM-NNN имеют контроль и связанный NFR-SEC
- [x] Методология Threat Modeling обоснована и зафиксирована в context.md
- [x] Trust Boundaries визуализированы с цветовой кодировкой
- [x] Нет ADR без связи с design.md (§) или TM (§)
- [x] Нет пустых обязательных ячеек в Traceability Matrix
- [x] Матрица Task → FR/NFR/TM полностью построена
- [x] context.md актуален

---

## Docs-Pipeline Traceability

| ID | Тип | Spec § | TM § | ADR | API Endpoint | Task IDs | Test IDs | Verify Method |
|----|-----|--------|------|-----|-------------|----------|----------|---------------|
| FR-001 | Functional | §FR-001 | — | — | CLI: `md-mmd-pdf import` | T-001, T-002 | TC-DOCX-001, TC-DOCX-002, TC-DOCX-003 | Unit test |
| FR-002 | Functional | §FR-002 | — | — | CI: `build:review` | T-004, T-005 | TC-DOCX-004, TC-DOCX-005 | E2E test |
| FR-003 | Functional | §FR-003 | TM-02 | — | CI: `build:final` | T-003, T-006 | TC-DOCX-006, TC-DOCX-007 | E2E test |
| FR-004 | Functional | §FR-004 | TM-01 | — | CLI: `md-mmd-pdf import` | T-007, T-008 | TC-DOCX-008, TC-DOCX-009 | Integration test |
| FR-005 | Functional | §FR-005 | — | — | CLI: `md-mmd-pdf import` | T-009 | TC-DOCX-010, TC-DOCX-011, TC-DOCX-012 | Unit + Integration |
| NFR-001 | Non-Functional | §NFR-001 | — | — | CI: `build:review/final` | T-005, T-006 | TC-PERF-DOCX-001, TC-PERF-DOCX-002 | Performance test |
| NFR-002 | Non-Functional | §NFR-002 | — | — | CI runners | T-005, T-006 | TC-INT-DOCX-001, TC-INT-DOCX-002, TC-INT-DOCX-003 | Cross-platform test |
| NFR-003 | Non-Functional | §NFR-003 | — | — | CLI: `md-mmd-pdf import` | T-009 | TC-DOCX-011 | Idempotency test |
| NFR-004 | Non-Functional | §NFR-004 | — | — | CI: `build:review` | T-004, T-005 | TC-DOCX-004, TC-DOCX-005 | Preservation test |
| NFR-SEC-001 | Security | §NFR-SEC-001 | TM-01 | — | CLI: `md-mmd-pdf import` | T-007, T-008 | TC-SEC-DOCX-001, TC-SEC-DOCX-002, TC-SEC-DOCX-003 | Security test |
| NFR-SEC-002 | Security | §NFR-SEC-002 | TM-02 | — | CI: `build:final` | T-003, T-006 | TC-SEC-DOCX-004 | Snapshot test |
| NFR-SEC-003 | Security | §NFR-SEC-003 | TM-03 | — | pre-commit / CI | T-013 | TC-SEC-DOCX-005, TC-SEC-DOCX-006 | Lint test |
| TM-01 | Threat | — | §TM-01 | — | — | T-007, T-008 | TC-SEC-DOCX-001, TC-SEC-DOCX-002, TC-DOCX-008 | Malformed DOCX test |
| TM-02 | Threat | — | §TM-02 | — | — | T-003, T-006 | TC-SEC-DOCX-004, TC-DOCX-006, TC-DOCX-007 | Snapshot diff test |
| TM-03 | Threat | — | §TM-03 | — | — | T-013 | TC-SEC-DOCX-005, TC-SEC-DOCX-006 | Lua lint test |

## Docs-Pipeline Verification Methods

| Test ID | Type | Verify Method |
|---------|------|---------------|
| TC-DOCX-001 | Functional | Unit test + verify parsed metadata fields |
| TC-DOCX-002 | Functional | Unit test + verify default status="open" |
| TC-DOCX-003 | Functional | Integration test + verify heading binding |
| TC-DOCX-004 | Functional | E2E test + verify review.docx comment count |
| TC-DOCX-005 | Functional | E2E test + verify metadata in DOCX |
| TC-DOCX-006 | Functional | E2E test + verify no [!COMMENT] in final.docx |
| TC-DOCX-007 | Functional | E2E test + verify regular quotes preserved |
| TC-DOCX-008 | Functional | Integration test + verify [!COMMENT] blocks added |
| TC-DOCX-009 | Functional | Integration test + verify heading binding |
| TC-DOCX-010 | Functional | Unit test + verify no duplicate added |
| TC-DOCX-011 | Functional | Integration test + verify idempotency |
| TC-DOCX-012 | Functional | Integration test + verify old block replaced |
| TC-SEC-DOCX-001 | Security | Malformed DOCX test + verify rejection |
| TC-SEC-DOCX-002 | Security | DOCX without comments.xml + verify warning |
| TC-SEC-DOCX-003 | Security | Oversized DOCX test + verify rejection |
| TC-SEC-DOCX-004 | Security | Snapshot test + verify clean final.docx |
| TC-SEC-DOCX-005 | Security | Lua linting + verify 0 errors |
| TC-SEC-DOCX-006 | Security | Lua linting failure + verify commit rejection |
| TC-PERF-DOCX-001 | Performance | Time measurement (≤ 2 min) |
| TC-PERF-DOCX-002 | Performance | Time measurement (≤ 2 min) |
| TC-INT-DOCX-001 | Cross-platform | GitHub Actions ubuntu-latest |
| TC-INT-DOCX-002 | Cross-platform | GitHub Actions windows-latest |
| TC-INT-DOCX-003 | Cross-platform | GitHub Actions macos-latest |

## Docs-Pipeline Definition of Done Checklist

- [ ] Все FR docs-pipeline покрыты ≥1 Task и ≥1 Test
- [ ] Все NFR docs-pipeline покрыты ≥1 Task, ≥1 Test и ≥1 Verify Method
- [ ] Все NFR-SEC docs-pipeline покрывают ≥1 TM-NNN и имеют Security-тест
- [ ] Все TM-NNN docs-pipeline имеют контроль и связанный NFR-SEC
- [ ] Матрица Task → FR/NFR/TM docs-pipeline полностью построена

