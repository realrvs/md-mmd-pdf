## Test Suite: comment-register

### TC-013: Мёрж по w:id — обновление существующего
- **Type**: Functional
- **Covers**: FR-005
- **TM Ref**: TM-01
- **Priority**: P0
#### Steps
1. Given `threads.yaml` с thread, содержащим `source_ids: [0]`
2. When запускается `merge_comments.py` на DOCX с `w:id=0` и новым текстом
3. Then entry обновлена (текст изменён), новая запись не создана

### TC-014: Мёрж по w:id — новый комментарий
- **Type**: Functional
- **Covers**: FR-005
- **TM Ref**: TM-01
- **Priority**: P0
#### Steps
1. Given `threads.yaml` с thread `TH-001`, `source_ids: [0]`
2. When запускается `merge_comments.py` на DOCX с `w:id=0` и `w:id=5`
3. Then `source_ids: [0, 5]`, новая entry добавлена в TH-001

### TC-015: Мёрж — orphaned thread
- **Type**: Functional
- **Covers**: FR-005
- **TM Ref**: —
- **Priority**: P1
#### Steps
1. Given `threads.yaml` с thread, `source_ids: [0]`
2. When запускается `merge_comments.py` на DOCX без `w:id=0`
3. Then thread помечен `status: orphaned`, не удалён

### TC-016: Идемпотентный мёрж
- **Type**: Functional
- **Covers**: NFR-005
- **TM Ref**: —
- **Priority**: P1
#### Steps
1. Given DOCX с комментариями и `threads.yaml`
2. When `merge_comments.py` запущен дважды на одном DOCX
3. Then второй запуск не добавляет новых entries

### TC-017: Anchor-текст вместо индекса
- **Type**: Functional
- **Covers**: FR-006
- **TM Ref**: —
- **Priority**: P0
#### Steps
1. Given `threads.yaml` с `anchor: "1. Введение"` и `anchor_hash`
2. When `apply_comments.py` ищет параграф по anchor
3. Then найден правильный параграф, даже если индекс изменился

### TC-018: Anchor не найден
- **Type**: Error Handling
- **Covers**: FR-006
- **TM Ref**: —
- **Priority**: P1
#### Steps
1. Given `threads.yaml` с anchor, которого нет в DOCX
2. When `apply_comments.py` запускается
3. Then выводится предупреждение, thread помечен `orphaned`

### TC-019: Генерация register
- **Type**: Functional
- **Covers**: FR-007
- **TM Ref**: —
- **Priority**: P1
#### Steps
1. Given `comments/threads.yaml` с 3 threads
2. When запускается `render_register.py`
3. Then `comments_register.md` содержит 3 thread с полной цепочкой
