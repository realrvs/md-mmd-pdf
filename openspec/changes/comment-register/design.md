## Context
Пайплайн conversations генерирует review/final DOCX из Markdown.
Обратный импорт из DOCX в Markdown работает, но теряет цепочки
обсуждений. Заказчик видит только плоские пузырьки.

## Goals / Non-Goals
**Goals:**
- `threads.yaml` — единственный источник комментариев
- Мёрж по `w:id` (детерминированный, без fuzzy)
- `apply_comments.py` читает threads.yaml
- `render_register.md` — журнал с цепочками

**Non-Goals:**
- Threaded replies в DOCX (ограничение python-docx)
- CLI для управления журналом (фаза 5)
- Визуальные статусы в DOCX

## Decisions

### Источник истины
```
threads.yaml (единственный источник)
    ├──► apply_comments.py ──► DOCX с живыми аннотациями
    ├──► render_register.py ──► comments_register.md
    └──► export_comments_to_md.py ──► comments_export.md (AUTO-GENERATED)
```

Все сгенерированные файлы помечены:
```markdown
<!-- AUTO-GENERATED from comments/threads.yaml — do not edit -->
```

### Мёрж по w:id
| Ситуация | Действие |
|---|---|
| `w:id` уже есть в `source_ids` | Обновить текст/автора |
| `w:id` новый, anchor+author совпадают | Добавить entry в thread |
| `w:id` новый, anchor новый | Новый thread |
| `w:id` пропал из DOCX | Пометить thread `orphaned` |

Приоритет идентификации:
1. `w:id` → exact match
2. `anchor + author + timestamp` → probable match
3. `anchor + text` (fuzzy) → fallback (с предупреждением)

### Anchor-текст вместо индекса
Хранить anchor-текст (первые 100 символов) + `anchor_hash` (sha256).
При `apply_comments.py` искать параграф по anchor-тексту, а не по индексу.
Если anchor не найден — сигнал о поломке, ручное вмешательство.

## Risks / Trade-offs
- **Риск**: `w:id` меняется при пересборке DOCX → **Митигация**:
  secondary key anchor+author+timestamp, fallback fuzzy
- **Риск**: заказчик пересоздаёт документ с нуля → **Митигация**:
  fuzzy match как fallback с предупреждением
- **Trade-off**: два формата комментариев (Markdown blockquote + живые
  аннотации) → приемлемо, разные представления одного источника
