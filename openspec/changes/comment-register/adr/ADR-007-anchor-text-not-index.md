# ADR-007: Anchor-текст + хеш вместо paragraph_index

**Status:** proposed
**Supersedes:** none
**Depends-on:** ADR-005

## Context
`paragraph_index` из `export_comments_to_md.py` ломается при
добавлении/удалении параграфов выше в документе.

## Decision
Хранить anchor-текст (первые 100 символов параграфа) + `anchor_hash`
(sha256 от anchor). При `apply_comments.py` искать параграф по
anchor-тексту, а не по индексу.

## Consequences
- **+** Стабильно при добавлении параграфов
- **+** `anchor_hash` ловит изменения anchor
- **-** Anchor не найден → сигнал о поломке, ручное вмешательство
- **-** Anchor должен быть уникальным (первые 100 символов)
