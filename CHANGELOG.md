# Changelog

Все значимые изменения в этом проекте документируются здесь.

Формат основан на [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
и проект придерживается [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-12

### Добавлено
- CLI: `md2docx` — генерация DOCX из Markdown
- CLI: `extract-comments` — извлечение комментариев из DOCX
- Пайплайн комментариев: `export_comments_to_md.py`, `merge_comments.py`, `apply_comments.py`, `render_register.py`
- Обратный импорт: `import_comments.py` — DOCX → `[!COMMENT]` в Markdown
- Lua-фильтр `strip-comments.lua` для final-сборки
- GitHub Actions: `docs.yml` (сборка review/final DOCX), `process-comments.yml` (PR-комментарии)
- OpenSpec: ADR-001…008, specs, test-specs, threat-model
- C4-диаграммы (3 уровня): context, container, component
- Тесты: `test_build.py`, `test_extract.py`, `test_import.py`, `test_merge.py`, `test_e2e.py`, `test_full_cycle.py`

### Изменено
- Удалена поддержка PDF (pymupdf, LaTeX, md2pdf)

[0.1.0]: https://github.com/realrvs/doc-review-hub/releases/tag/v0.1.0
