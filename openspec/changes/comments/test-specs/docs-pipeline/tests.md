# Test Specification: docs-pipeline

## Functional Tests

### Test: TC-DOCX-001 — Comment markup parsing
- **ID**: TC-DOCX-001
- **Type**: Unit
- **FR**: FR-001
- **TM**: —
- **Scenario**: Парсинг блока `[!COMMENT]` с метаданными
- **GIVEN** Markdown-строка `> [!COMMENT] author=Иванов date=2026-12-01 status=open`
- **WHEN** запускается парсер комментариев
- **THEN** извлечены поля: `author="Иванов"`, `date="2026-12-01"`, `status="open"`

### Test: TC-DOCX-002 — Comment markup without status
- **ID**: TC-DOCX-002
- **Type**: Unit
- **FR**: FR-001
- **TM**: —
- **Scenario**: Блок `[!COMMENT]` без опционаального поля `status`
- **GIVEN** Markdown-строка `> [!COMMENT] author=Петров date=2026-12-01`
- **WHEN** запускается парсер
- **THEN** `status` по умолчанию `"open"`

### Test: TC-DOCX-003 — Multiple comments to same heading
- **ID**: TC-DOCX-003
- **Type**: Integration
- **FR**: FR-001
- **TM**: —
- **Scenario**: Два блока `[!COMMENT]` после одного заголовка
- **GIVEN** Markdown с заголовком `## Введение` и двумя блоками `[!COMMENT]`
- **WHEN** запускается привязка к заголовкам
- **THEN** оба комментария имеют `heading="## Введение"`

### Test: TC-DOCX-004 — Review build preserves comments
- **ID**: TC-DOCX-004
- **Type**: E2E
- **FR**: FR-002
- **TM**: —
- **Scenario**: Генерация review DOCX
- **GIVEN** Markdown с 5 блоками `[!COMMENT]`
- **WHEN** запускается `build:review`
- **THEN** `review.docx` содержит 5 видимых цитат-комментариев

### Test: TC-DOCX-005 — Review build metadata
- **ID**: TC-DOCX-005
- **Type**: E2E
- **FR**: FR-002
- **TM**: —
- **Scenario**: Метаданные комментариев в review DOCX
- **GIVEN** Markdown с комментарием `author="Иванов А.А." date="2026-12-01" status="open"`
- **WHEN** генерируется `review.docx`
- **THEN** все три поля доступны при извлечении из DOCX

### Test: TC-DOCX-006 — Final build strips comments
- **ID**: TC-DOCX-006
- **Type**: E2E
- **FR**: FR-003
- **TM**: TM-02
- **Scenario**: Lua-фильтр удаляет `[!COMMENT]`
- **GIVEN** Markdown с 5 блоками `[!COMMENT]`
- **WHEN** запускается `build:final`
- **THEN** `final.docx` не содержит строк `[!COMMENT]`

### Test: TC-DOCX-007 — Final build preserves regular quotes
- **ID**: TC-DOCX-007
- **Type**: E2E
- **FR**: FR-003
- **TM**: TM-02
- **Scenario**: Обычные цитаты не удаляются
- **GIVEN** Markdown с 3 обычными blockquote и 2 блоками `[!COMMENT]`
- **WHEN** запускается `build:final`
- **THEN** 3 обычные цитаты присутствуют в `final.docx`

### Test: TC-DOCX-008 — Reverse import extracts comments
- **ID**: TC-DOCX-008
- **Type**: Integration
- **FR**: FR-004
- **TM**: TM-01
- **Scenario**: Извлечение комментариев из DOCX
- **GIVEN** DOCX с 3 комментариями Word
- **WHEN** запускается `import_comments.py --docx feedback.docx --md source.md`
- **THEN** в `source.md` добавлены 3 блока `[!COMMENT]`

### Test: TC-DOCX-009 — Reverse import heading binding
- **ID**: TC-DOCX-009
- **Type**: Integration
- **FR**: FR-004
- **TM**: TM-01
- **Scenario**: Привязка комментария к ближайшему заголовку
- **GIVEN** DOCX с комментарием, привязанным к абзацу раздела «2. Методы»
- **WHEN** запускается импорт
- **THEN** блок `[!COMMENT]` дописан после заголовка `## Методы`

### Test: TC-DOCX-010 — Reverse import deduplication
- **ID**: TC-DOCX-010
- **Type**: Unit
- **FR**: FR-004, FR-005
- **TM**: —
- **Scenario**: Дедупликация по хешу текста
- **GIVEN** Markdown уже содержит `[!COMMENT]` с текстом «Убрать абзац»
- **WHEN** импортируется DOCX с таким же комментарием
- **THEN** новый блок не добавлен

### Test: TC-DOCX-011 — Reverse import idempotency
- **ID**: TC-DOCX-011
- **Type**: Integration
- **FR**: FR-005
- **TM**: —
- **Scenario**: Повторный импорт одинакового DOCX
- **GIVEN** Markdown с 2 блоками `[!COMMENT]` из DOCX
- **WHEN** тот же DOCX импортируется повторно
- **THEN** Markdown не изменён (0 новых блоков)

### Test: TC-DOCX-012 — Reverse import updated comment
- **ID**: TC-DOCX-012
- **Type**: Integration
- **FR**: FR-005
- **TM**: —
- **Scenario**: Обновлённый DOCX заменяет старый комментарий
- **GIVEN** Markdown с блоком `[!COMMENT]` и DOCX с изменённым текстом
- **WHEN** запускается импорт
- **THEN** старый блок удалён, добавлен новый

## Security Tests

### Test: TC-SEC-DOCX-001 — Malformed DOCX validation
- **ID**: TC-SEC-DOCX-001
- **Type**: Unit
- **FR**: —
- **NFR**: NFR-SEC-001
- **TM**: TM-01
- **Scenario**: Битый DOCX отклоняется
- **GIVEN** ZIP-архив с расширением `.docx`, не являющийся DOCX
- **WHEN** запускается импорт
- **THEN** выводится ошибка валидации, обработка прерывается

### Test: TC-SEC-DOCX-002 — DOCX without comments.xml
- **ID**: TC-SEC-DOCX-002
- **Type**: Unit
- **FR**: —
- **NFR**: NFR-SEC-001
- **TM**: TM-01
- **Scenario**: DOCX без `word/comments.xml`
- **GIVEN** DOCX без `word/comments.xml`
- **WHEN** запускается импорт
- **THEN** выводится предупреждение, Markdown не изменяется

### Test: TC-SEC-DOCX-003 — Oversized DOCX
- **ID**: TC-SEC-DOCX-003
- **Type**: Unit
- **FR**: —
- **NFR**: NFR-SEC-001
- **TM**: TM-01
- **Scenario**: DOCX > 50 МБ
- **GIVEN** DOCX размером > 50 МБ
- **WHEN** запускается импорт
- **THEN** выводится ошибка превышения размера

### Test: TC-SEC-DOCX-004 — Final DOCX clean snapshot
- **ID**: TC-SEC-DOCX-004
- **Type**: E2E
- **FR**: —
- **NFR**: NFR-SEC-002
- **TM**: TM-02
- **Scenario**: Snapshot-тест чистоты final DOCX
- **GIVEN** Markdown с 5 блоками `[!COMMENT]`
- **WHEN** генерируется `final.docx`
- **THEN** извлечение текста не содержит `[!COMMENT]`

### Test: TC-SEC-DOCX-005 — Lua linting passes
- **ID**: TC-SEC-DOCX-005
- **Type**: Unit
- **FR**: —
- **NFR**: NFR-SEC-003
- **TM**: TM-03
- **Scenario**: Валидный Lua-фильтр проходит линтинг
- **GIVEN** `ci/strip-comments.lua` с корректным синтаксисом
- **WHEN** запускается `luacheck ci/strip-comments.lua`
- **THEN** 0 ошибок, 0 предупреждений

### Test: TC-SEC-DOCX-006 — Lua linting fails
- **ID**: TC-SEC-DOCX-006
- **Type**: Unit
- **FR**: —
- **NFR**: NFR-SEC-003
- **TM**: TM-03
- **Scenario**: Невалидный Lua-фильтр блокирует коммит
- **GIVEN** `strip-comments.lua` с синтаксической ошибкой
- **WHEN** запускается pre-commit hook
- **THEN** коммит отклонён с сообщением об ошибке

## Performance Tests

### Test: TC-PERF-DOCX-001 — Review build performance
- **ID**: TC-PERF-DOCX-001
- **Type**: Performance
- **FR**: —
- **NFR**: NFR-001
- **TM**: —
- **Scenario**: Сборка review DOCX ≤ 2 мин
- **GIVEN** Markdown с 50 страницами и 10 комментариями
- **WHEN** запускается `build:review`
- **THEN** время ≤ 2 мин

### Test: TC-PERF-DOCX-002 — Final build performance
- **ID**: TC-PERF-DOCX-002
- **Type**: Performance
- **FR**: —
- **NFR**: NFR-001
- **TM**: —
- **Scenario**: Сборка final DOCX ≤ 2 мин
- **GIVEN** Markdown с 50 страницами и 10 комментариями
- **WHEN** запускается `build:final`
- **THEN** время ≤ 2 мин

## Cross-Platform Tests

### Test: TC-INT-DOCX-001 — Build on Ubuntu
- **ID**: TC-INT-DOCX-001
- **Type**: E2E
- **FR**: —
- **NFR**: NFR-002
- **TM**: —
- **Scenario**: Сборка на ubuntu-latest
- **GIVEN** ubuntu-latest runner с Pandoc 3.x
- **WHEN** запускаются `build:review` и `build:final`
- **THEN** оба артефакта сгенерированы

### Test: TC-INT-DOCX-002 — Build on Windows
- **ID**: TC-INT-DOCX-002
- **Type**: E2E
- **FR**: —
- **NFR**: NFR-002
- **TM**: —
- **Scenario**: Сборка на windows-latest
- **GIVEN** windows-latest runner с Pandoc 3.x
- **WHEN** запускаются `build:review` и `build:final`
- **THEN** оба артефакта сгенерированы

### Test: TC-INT-DOCX-003 — Build on macOS
- **ID**: TC-INT-DOCX-003
- **Type**: E2E
- **FR**: —
- **NFR**: NFR-002
- **TM**: —
- **Scenario**: Сборка на macos-latest
- **GIVEN** macos-latest runner с Pandoc 3.x
- **WHEN** запускаются `build:review` и `build:final`
- **THEN** оба артефакта сгенерированы
