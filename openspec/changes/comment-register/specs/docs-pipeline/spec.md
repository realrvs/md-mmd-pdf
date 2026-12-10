## ADDED Requirements

### Requirement: Журнал замечаний (ID: FR-005)
Система SHALL хранить комментарии в `comments/threads.yaml` как
структурированный журнал с цепочками обсуждений.

#### Scenario: Структура журнала
- **GIVEN** `comments/threads.yaml`
- **THEN** он содержит список threads, каждый с `id`, `anchor`,
  `anchor_hash`, `status`, `source_ids`, `entries`
- **THEN** каждая entry содержит `id`, `source_id`, `author`,
  `timestamp`, `text`, `parent_id`

#### Scenario: Мёрж по w:id
- **GIVEN** DOCX с комментариями и существующий `threads.yaml`
- **WHEN** запускается `merge_comments.py`
- **THEN** комментарии с существующим `w:id` обновляются (не дублируются)
- **THEN** новые `w:id` добавляются как entries в существующие threads
  (по anchor+author) или создают новые threads

#### Scenario: Идентификация мёржа
- **GIVEN** комментарий из DOCX
- **WHEN** определяется его связь с журналом
- **THEN** приоритет: `w:id` → anchor+author+timestamp → fallback с предупреждением

#### Scenario: Удалённые комментарии
- **GIVEN** комментарий удалён из DOCX
- **WHEN** запускается мёрж
- **THEN** thread помечается `orphaned`, не удаляется (сохранение истории)

### Requirement: Применение комментариев к DOCX (ID: FR-006)
Система SHALL генерировать DOCX с живыми аннотациями из `threads.yaml`.

#### Scenario: Применение комментариев
- **GIVEN** чистый DOCX и `threads.yaml`
- **WHEN** запускается `apply_comments.py`
- **THEN** в DOCX добавляются комментарии Word через `doc.add_comment()`
- **THEN** комментарии привязаны к anchor-тексту параграфа

### Requirement: Журнал-регистрация (ID: FR-007)
Система SHALL генерировать `comments_register.md` — полный журнал
с цепочками, статусами и историей.

#### Scenario: Генерация журнала
- **GIVEN** `comments/threads.yaml`
- **WHEN** запускается `render_register.py`
- **THEN** создаётся Markdown-файл с таблицей threads и entries
- **THEN** каждый thread содержит полную цепочку обсуждений

### Requirement: Идемпотентный мёрж (ID: NFR-005)
Повторный мёрж из одного и того же DOCX SHALL не создавать дубликатов.

#### Scenario: Повторный мёрж
- **GIVEN** DOCX с комментариями и `threads.yaml`
- **WHEN** `merge_comments.py` запущен дважды на одном DOCX
- **THEN** второй запуск не добавляет новых entries
