## Why
Заказчик комментирует DOCX и видит только плоские пузырьки. Диалог
(цепочки ответов) теряется. Markdown с `[!COMMENT]` не показывает
статусы и историю обсуждений. Нужен структурированный журнал замечаний
(`threads.yaml`), который становится источником истины по диалогу,
а DOCX остаётся презентационным артефактом.

Метрики успеха:
- 100% комментариев сохраняются с полной цепочкой обсуждений
- 0 дубликатов при повторном импорте (идемпотентный мёрж по `w:id`)
- Время мёржа ≤ 5 сек на документ
- Статусы (open/resolved/wontfix) видны в журнале

## What Changes
- `comments/threads.yaml` — журнал замечаний с threads/entries/source_ids
- Мёрж DOCX → threads.yaml по `w:id` (детерминированный, не fuzzy)
- `apply_comments.py` читает threads.yaml вместо comments_export.md
- `render_register.py` генерирует comments_register.md с цепочками
- `export_comments_to_md.py` сохраняет source_id в YAML
- Все сгенерированные файлы помечены `AUTO-GENERATED`

## Impact
- Затронутые capabilities: docs-build, comment-register, ci-pipeline
- Затронутые команды: docs-team (владелец), заказчик (журнал)
- Целевые метрики: см. Why
- Security-профиль: `{"baseline": true}` — внутренний docs-пайплайн
