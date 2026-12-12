# ADR-005: threads.yaml — единственный источник комментариев

## Status
Proposed

## Context
Существующий пайплайн хранит комментарии в двух местах:
- Markdown: `[!COMMENT]` blockquote
- DOCX: живые аннотации

При обратном импорте из DOCX в Markdown теряются цепочки обсуждений.
Нет единого источника истины.

## Decision
`comments/threads.yaml` становится единственным источником комментариев.
Все другие представления генерируются из него:
- `apply_comments.py` → DOCX с живыми аннотациями
- `render_register.py` → comments_register.md
- `export_comments_to_md.py` → comments_export.md (AUTO-GENERATED)

## Consequences
- **+** Единый источник, нет противоречий
- **+** Цепочки и статусы сохраняются
- **+** Идемпотентный мёрж по `w:id`
- **-** Все сгенерированные файлы помечены AUTO-GENERATED
- **-** Команда должна редактировать только threads.yaml
- CLI-команды `md-review threads export/merge/apply/render`
  НЕ входят в v1; до их появления этот ADR не принят.
