# Apply: Deployment and Migration Plan

## Миграции

- [ ] **initial-setup**: Инициализация структуры проекта (pyproject.toml, .gitignore, config.yaml) (`pyproject.toml`, `.gitignore`, `config.yaml`)
  - **Rollback:** Удаление созданных файлов, возврат к исходному состоянию

- [ ] **cli-interface**: Добавление CLI-интерфейса с click (`md_mmd_pdf/cli.py`)
  - **Rollback:** Удаление `md_mmd_pdf/` пакета

- [ ] **pdf-generation**: Добавление генерации PDF через Pandoc (`md_mmd_pdf/commands/pdf.py`, `generate.sh`)
  - **Rollback:** Удаление PDF-зависимостей, возврат к генерации только через `generate-pdf.ps1`

- [ ] **docx-generation**: Добавление генерации DOCX (`md_mmd_pdf/commands/docx.py`)
  - **Rollback:** Удаление DOCX-команды

- [ ] **comment-extraction**: Добавление извлечения комментариев (`md_mmd_pdf/commands/extract.py`)
  - **Rollback:** Удаление extract-команды

- [ ] **anchor-rebinding**: Добавление anchor-based rebinding (`md_mmd_pdf/commands/extract.py::rebind_comments_to_md`)
  - **Rollback:** Удаление функции rebind_comments_to_md, возврат к line-number привязке

- [ ] **github-actions**: Добавление GitHub Actions workflow (`.github/workflows/process-comments.yml`)
  - **Rollback:** Удаление workflow-файла

## Feature Flags

| Flag | Default | TTL | Связанный FR | Связанный TM |
|---|---|---|---|---|
| `ENABLE_ANCHOR_REBINDING` | true | — | FR-005 | — |
| `ENABLE_GITHUB_ACTIONS` | true | — | FR-009 | — |
| `ENABLE_DOCX_GENERATION` | true | — | FR-002 | — |
| `ENABLE_DOCX_EXTRACTION` | true | — | FR-004 | — |

## Canary Deployment

1. **Шаг 1:** Развернуть на 10% пользователей (локально, через `pip install -e .`)
2. **Шаг 2:** Собрать обратную связь по CLI-интерфейсу и config.yaml
3. **Шаг 3:** Развернуть на 50% пользователей
4. **Шаг 4:** Проверить GitHub Actions workflow на PR с комментариями
5. **Шаг 5:** Полный rollout (100%)

## Rollback Plan

1. **Шаг 1:** Откат на предыдущую версию через `pip install md-mmd-pdf==<previous-version>`
2. **Шаг 2:** Удаление `.github/workflows/process-comments.yml` если workflow вызывает проблемы
3. **Шаг 3:** Возврат к `generate-pdf.ps1` если `generate.sh` не работает на Linux/macOS
4. **Шаг 4:** Отключение anchor-based rebinding если привязка работает некорректно
5. **Шаг 5:** Мониторинг ошибок в течение 24 часов после rollback
