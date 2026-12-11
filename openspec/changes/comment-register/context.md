# Context

## Threat Model
- **Методология:** Baseline (минимальный)
- **Обоснование:** `security_context: {baseline: true}` — внутренний
  docs-пайплайн, нет PII/секретов/регуляторики
- **Ключевые угрозы:** TM-01 (Medium) — целостность threads.yaml

## Принятые ADR
- ADR-005: `threads.yaml` — единственный источник комментариев (Proposed)
- ADR-006: Мёрж по `w:id`, не по fuzzy (Proposed)
- ADR-007: Anchor-текст + хеш вместо paragraph_index (Proposed)

## Согласованные endpoints
- `merge_comments.py` — мёрж DOCX → threads.yaml
  - `--docx <file>` — путь к DOCX с комментариями
  - `--yaml <file>` — путь к threads.yaml
  - `--dry-run` — показать изменения без записи
- `apply_comments.py` — применение threads.yaml → DOCX
  - `--docx <file>` — чистый DOCX
  - `--yaml <file>` — путь к threads.yaml
  - `--output <file>` — выходной DOCX
- `render_register.py` — генерация comments_register.md
  - `--yaml <file>` — путь к threads.yaml
  - `--output <file>` — выходной Markdown

## Открытые вопросы
- [ ] CLI для управления журналом (`md-mmd-pdf threads add/list/resolve`)?
  - **Рекомендация:** фаза 5, не в MVP
- [ ] Визуальные статусы в DOCX?
  - **Рекомендация:** нет, статусы только в журнале

## Пропущенные артефакты
- (нет)
