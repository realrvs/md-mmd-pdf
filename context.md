# Context
## Proposal
- **Feature:** Markdown to PDF/DOCX with Comment Extraction
- **Domain:** md-converter
- **Security:** baseline (no PII, no secrets, no external integrations)
- **Status:** ✅ Generated

## Threat Model
- **Методология:** baseline (security_context: {"baseline": true})
- **Обоснование:** проект не работает с персональными данными, секретами или внешними интеграциями. Обрабатывает локальные файлы Markdown/PDF/DOCX.
- **Ключевые угрозы:** TM-01 (Low — malformed PDF), TM-02 (Low — malformed DOCX), TM-03 (Medium — missing XeLaTeX)

## Принятые ADR
- ADR-001: CLI Interface (Accepted) — click + YAML config
- ADR-002: Anchor-Based Rebinding (Accepted) — text matching, not line numbers
- ADR-003: Graceful Error Handling (Accepted) — continue on error, warnings
- ADR-004: YAML Configuration (Accepted) — config.yaml + CLI override

## Согласованные endpoints
- Пока нет (CLI-инструмент, не REST API)

## Открытые вопросы
- [ ] Нужно ли поддерживать дополнительные форматы входа (HTML, RTF)?
- [ ] Требуется ли пакетная обработка нескольких документов?
- [ ] Нужна ли поддержка пользовательских шаблонов LaTeX?

## Пропущенные артефакты
- Пока нет
