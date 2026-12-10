# Customer Comments Workflow — Scheme 2

Артефакты OpenSpec v1.x для фичи «видимые blockquote-комментарии +
Lua-фильтр + обратный импорт комментариев Word».

## Структура

| Файл | Артефакт | Назначение |
|---|---|---|
| `proposal.md` | proposal | Why / What / Impact |
| `specs/docs-pipeline/spec.md` | specs | FR/NFR в EARS |
| `design.md` | design | Архитектура, потоки, стек |
| `threat-model.md` | threat-model | Baseline TM, TB, угрозы |
| `adr/ADR-002-...md` | adr | Разметка + фильтрация |
| `api/api-contract.yaml` | api-contract | Внутренний CLI-контракт |
| `test-specs/docs-pipeline/tests.md` | test-specs | TC-DOCX-001…TC-INT-DOCX-003 |
| `tasks.md` | tasks | T-001…T-013 |
| `apply.md` | apply | Миграции, флаги, canary |
| `context.md` | context | Сводка состояния |
| `ci/strip-comments.lua` | код | Lua-фильтр (заглушка) |
| `scripts/` | код | import_comments.py (T-007) |
| `tests/` | код | test_build.py / test_import.py / test_security.py |
| `.github/workflows/` | CI | build:review / build:final |

## Pipeline

```
proposal -> specs -> design -> threat-model -> adr
        -> api-contract -> test-specs -> tasks -> apply
```

## Definition of Done

См. `context.md` и Traceability Matrix в родительском документе.