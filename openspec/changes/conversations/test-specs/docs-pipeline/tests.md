## Test Suite: docs-pipeline

### TC-001: Разметка комментария распознаётся
- **Type**: Functional
- **Covers**: FR-001
- **TM Ref**: —
- **Priority**: P1
#### Steps
1. Given Markdown с blockquote `[!COMMENT] Иванов, 2024-06-10`
2. When запускается валидатор разметки
3. Then блок распознан как комментарий (1 найден)
#### Data
- Input: `> [!COMMENT] Иванов, 2024-06-10` + текст
- Expected Output: `{count: 1}`

### TC-002: Обычная цитата не считается комментарием
- **Type**: Functional
- **Covers**: FR-001
- **TM Ref**: —
- **Priority**: P2
#### Steps
1. Given blockquote без маркера
2. When запускается валидатор
3. Then блок не считается комментарием (0 найдено)

### TC-003: Review-DOCX содержит все комментарии
- **Type**: Integration
- **Covers**: FR-002
- **TM Ref**: —
- **Priority**: P0
#### Steps
1. Given Markdown с 3 комментариями
2. When запускается `build:review`
3. Then в DOCX ровно 3 блока в стиле «Цитата»
#### Data
- Input: 3 блока `[!COMMENT]`
- Expected Output: `docx.comment_blocks == 3`

### TC-004: Final-DOCX не содержит комментариев
- **Type**: Integration
- **Covers**: FR-003
- **TM Ref**: TM-02
- **Priority**: P0
#### Steps
1. Given Markdown с 3 комментариями
2. When запускается `build:final`
3. Then в DOCX 0 блоков `[!COMMENT]`

### TC-005: Final-DOCX сохраняет остальной текст
- **Type**: Integration
- **Covers**: NFR-003
- **TM Ref**: TM-02
- **Priority**: P0
#### Steps
1. Given review-DOCX и final-DOCX
2. When сравнивается текст без блоков комментариев
3. Then diff пуст

### TC-006: Импорт «живых» комментариев Word
- **Type**: Integration
- **Covers**: FR-004
- **TM Ref**: TM-01
- **Priority**: P0
#### Steps
1. Given DOCX с 2 нативными комментариями Word
2. When запускается `import_comments.py`
3. Then в Markdown добавлено 2 блока `[!COMMENT]`

### TC-007: Идемпотентность импорта
- **Type**: Integration
- **Covers**: FR-004
- **TM Ref**: —
- **Priority**: P1
#### Steps
1. Given DOCX, импортированный один раз
2. When импорт запускается повторно
3. Then новых блоков не добавлено (skipped == 2)

### TC-008: Идемпотентность сборки
- **Type**: Integration
- **Covers**: NFR-001
- **TM Ref**: —
- **Priority**: P1
#### Steps
1. Given коммит X
2. When `build:review` запущен дважды
3. Then diff DOCX (без `core.xml`) пуст

### TC-009: Время сборки
- **Type**: Performance
- **Covers**: NFR-002
- **TM Ref**: —
- **Priority**: P2
#### Steps
1. Given документ <= 200 страниц
2. When запускается сборка
3. Then длительность <= 120 с

### TC-010: Валидация импортируемого DOCX
- **Type**: Security
- **Covers**: NFR-SEC-001
- **TM Ref**: TM-01
- **Priority**: P1
#### Steps
1. Given битый DOCX (без `word/comments.xml`)
2. When запускается импорт
3. Then возвращается ошибка 400, репозиторий не изменён

### TC-011: Snapshot-тест фильтрации
- **Type**: Security
- **Covers**: NFR-SEC-002
- **TM Ref**: TM-02
- **Priority**: P0
#### Steps
1. Given эталонный Markdown с комментариями
2. When запускается `build:final`
3. Then DOCX совпадает с эталонным snapshot без комментариев

### TC-012: Линт Lua-фильтра
- **Type**: Security
- **Covers**: NFR-SEC-003
- **TM Ref**: TM-03
- **Priority**: P1
#### Steps
1. Given `strip-comments.lua`
2. When запускается `luacheck`
3. Then 0 ошибок