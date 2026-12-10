## Phase 1: Markdown-разметка (001–099)
- [ ] T-001: Добавить соглашение о разметке `[!COMMENT]` в CONTRIBUTING.md (docs/CONTRIBUTING.md)
  - **FR/NFR**: FR-001
  - **Estimate**: 1
  - **Dependencies**: —
- [ ] T-002: Написать скрипт-мигратор существующих документов (scripts/migrate_comments.py)
  - **FR/NFR**: FR-001
  - **Estimate**: 3
  - **Dependencies**: T-001

## Phase 2: Фильтрация и сборка (101–199)
- [ ] T-003: Реализовать `strip-comments.lua` (ci/strip-comments.lua)
  - **FR/NFR**: FR-003, NFR-SEC-002
  - **TM Ref**: TM-02
  - **Estimate**: 2
  - **Dependencies**: T-001
- [ ] T-004: Обновить `reference.docx` — стиль «Цитата» как блок комментария (ci/reference.docx)
  - **FR/NFR**: FR-002
  - **Estimate**: 2
  - **Dependencies**: —
- [ ] T-005: Настроить job `build:review` (.github/workflows/docs.yml)
  - **FR/NFR**: FR-002, NFR-002
  - **Estimate**: 2
  - **Dependencies**: T-004
- [ ] T-006: Настроить job `build:final` с Lua-фильтром (.github/workflows/docs.yml)
  - **FR/NFR**: FR-003, NFR-SEC-002
  - **TM Ref**: TM-02
  - **Estimate**: 2
  - **Dependencies**: T-003, T-005

## Phase 3: Обратный импорт (201–299)
- [ ] T-007: Реализовать `import_comments.py` (scripts/import_comments.py)
  - **FR/NFR**: FR-004, NFR-SEC-001
  - **TM Ref**: TM-01
  - **Estimate**: 5
  - **Dependencies**: T-001
- [ ] T-008: Добавить валидацию структуры DOCX (scripts/validate_docx.py)
  - **FR/NFR**: NFR-SEC-001
  - **TM Ref**: TM-01
  - **Estimate**: 2
  - **Dependencies**: T-007
- [ ] T-009: Добавить дедупликацию импорта по хешу (scripts/import_comments.py)
  - **FR/NFR**: FR-004
  - **Estimate**: 2
  - **Dependencies**: T-007

## Phase 4: Тесты и линт (301–399)
- [ ] T-010: Реализовать TC-DOCX-001…TC-DOCX-007 (tests/test_build.py)
  - **FR/NFR**: FR-001, FR-002, FR-003, NFR-001, NFR-003, NFR-SEC-002
  - **TM Ref**: TM-02
  - **Estimate**: 3
  - **Dependencies**: T-003, T-005, T-006
- [ ] T-011: Реализовать TC-DOCX-008…TC-DOCX-012 (tests/test_import.py)
  - **FR/NFR**: FR-004, FR-005, NFR-003
  - **TM Ref**: TM-01
  - **Estimate**: 3
  - **Dependencies**: T-007
- [ ] T-012: Реализовать TC-SEC-DOCX-001…TC-SEC-DOCX-003 (tests/test_security.py)
  - **FR/NFR**: NFR-SEC-001
  - **TM Ref**: TM-01
  - **Estimate**: 2
  - **Dependencies**: T-008
- [ ] T-013: Добавить `luacheck` в pre-commit и CI (tests/test_security.py)
  - **FR/NFR**: NFR-SEC-003
  - **TM Ref**: TM-03
  - **Estimate**: 1
  - **Dependencies**: T-003