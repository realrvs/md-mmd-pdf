# ADR-006: Мёрж по w:id, не по fuzzy

## Status
Proposed

## Context
Fuzzy match по `anchor + author + text` даёт ложные срабатывания
(два разных замечания с похожим текстом) и пропуски
(заказчик перефразировал).

## Decision
Мёрж детерминированный по `w:id` из `word/comments.xml`:
1. `w:id` → exact match (обновить entry)
2. `anchor + author + timestamp` → probable match (добавить entry)
3. `anchor + text` (fuzzy) → fallback (с предупреждением)

В threads.yaml:
- `source_ids: [w:id, ...]` на уровне thread
- `source_id: w:id` на уровне entry

## Consequences
- **+** Детерминированный, предсказуемый
- **+** Идемпотентный
- **-** При пересборке DOCX `w:id` меняется (secondary key)
- **-** Fallback нужен только при полном пересоздании
- CLI-команды `md-review threads export/merge/apply/render`
  НЕ входят в v1; до их появления этот ADR не принят.
