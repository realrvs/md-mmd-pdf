## Phase 1: Источник истины (401–499)
- [x] T-014: Создать `comments/threads.yaml` — структура thread/entry/source_ids
  - **FR/NFR**: FR-005, NFR-005
  - **Estimate**: 2
  - **Dependencies**: —
  - **Issue**: #37
- [x] T-015: Обновить `export_comments_to_md.py` — сохранять source_id в YAML
  - **FR/NFR**: FR-005
  - **Estimate**: 2
  - **Dependencies**: T-014
  - **Issue**: #32

## Phase 2: Мёрж (501–599)
- [x] T-016: Реализовать мёрж DOCX → threads.yaml по `w:id` (scripts/merge_comments.py)
  - **FR/NFR**: FR-005, NFR-005
  - **TM Ref**: TM-01
  - **Estimate**: 5
  - **Dependencies**: T-015
  - **Issue**: #35
- [x] T-017: Добавить тесты на мёрж (tests/test_merge.py)
  - **FR/NFR**: FR-005, NFR-005
  - **TM Ref**: TM-01
  - **Estimate**: 3
  - **Dependencies**: T-016
  - **Issue**: #34

## Phase 3: Применение и регистрация (601–699)
- [x] T-018: Обновить `apply_comments.py` — читать threads.yaml вместо comments_export.md
  - **FR/NFR**: FR-006
  - **Estimate**: 3
  - **Dependencies**: T-016
  - **Issue**: #33
- [x] T-019: Реализовать `render_register.py` — генерация comments_register.md
  - **FR/NFR**: FR-007
  - **Estimate**: 3
  - **Dependencies**: T-016
  - **Issue**: #38
