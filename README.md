# md-mmd-pdf

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Pandoc](https://img.shields.io/badge/Pandoc-3.x-blue.svg)](https://pandoc.org/)
[![Python](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![PowerShell](https://img.shields.io/badge/PowerShell-5391FE.svg?logo=powershell&logoColor=white)](https://microsoft.com/powershell)

Конвертация Markdown в DOCX с автоматическим извлечением комментариев из аннотаций DOCX.

## Возможности

- **Генерация DOCX** из Markdown через Pandoc
- **Извлечение комментариев** из аннотаций DOCX
- **Извлечение авторов** из комментариев
- **Привязка комментариев** к строкам текста документа
- **Генерация таблиц** с комментариями и ответами в формате Markdown
- **Живые комментарии Word** — конвертация Markdown-комментариев в реальные аннотации Word
- **Журнал потоковых обсуждений** — структурированное отслеживание обсуждений на основе YAML
- **CI-интеграция** — автоматическое извлечение и публикация комментариев в PR

## Архитектура

Диаграммы модели C4 (3 уровня):

### Контекст системы (Уровень 1)

```mermaid
C4Context
  title Система контекста — md-mmd-pdf

  Person(user, "Автор /\nРецензент", "Редактирует markdown,\nизучает комментарии,\nгенерирует документы")
  System(system, "md-mmd-pdf\nКонвейер комментариев\nи документов", "Инструмент и CI-пайплайн\nдля конвертации Markdown\nв DOCX с комментариями")

  System_Ext(pandoc, "Pandoc 3.x", "Основной движок\nконвертации\nMarkdown → DOCX/PDF")
  System_Ext(github, "GitHub API", "Публикация\nкомментариев\nв Pull Request")
  System_Ext(filesys, "Файловая система", "Хранение файлов:\nDOCX, PDF,\nYAML, Markdown,\nJSON, Lua")

  Rel(user, system, "использует")
  Rel(system, pandoc, "конвертирует")
  Rel(system, github, "публикует")
  Rel(system, filesys, "читает/записывает")

  UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

### Контейнеры (Уровень 2)

```mermaid
C4Container
  title Контейнеры — md-mmd-pdf

  Person(user, "Автор /\nРецензент", "")
  System_Boundary(cli, "CLI") {
    Component(cmd_line, "CLI Layer\nPython/click", "Маршрутизация команд\nзагрузка конфигурации")
  }

  System_Ext(pandoc, "Pandoc 3.x", "Конвертация\nMarkdown → DOCX/PDF")

  Container_Ext(markdown, "Markdown\nSource", "Исходные файлы\ntext.md", "Текст документов")
  Container_Ext(docx, "DOCX\nDocuments", "Выводимые файлы\nreview.docx, final.docx", "Финальные документы")
  Container_Ext(yaml, "YAML\n(threads.yaml)", "Структурированные\nобсуждения", "Потоковые комментарии")
  Container_Ext(json, "JSON\n(comments)", "Извлечённые\nкомментарии", "unified.json")
  Container_Ext(lua, "Lua\nFilter", "Фильтр Pandoc\nstrip-comments.lua", "Удаление [!COMMENT]")

  Rel(user, cmd_line, "вызывает команды:\nextract, docx, pdf, import")
  Rel(cmd_line, markdown, "читает")
  Rel(cmd_line, docx, "создаёт")
  Rel(cmd_line, yaml, "работает с")
  Rel(cmd_line, json, "работает с")
  Rel(cmd_line, pandoc, "вызывает для\nконвертации")
  Rel(pandoc, docx, "review.docx\n(with comments)")
  Rel(pandoc, docx, "final.docx\n(comments stripped)")
  Rel(cmd_line, lua, "применяет")

  UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="2")
```

### Компоненты (Уровень 3)

```mermaid
C4Component
  title Компоненты — docs-pipeline

  Person(user, "Автор /\nРецензент", "")
  System_Boundary(pipeline, "docs-pipeline") {
    Component(export, "export_comments_to_md.py", "Экспорт комментариев\nDOCX → threads.yaml", "Язык: Python")
    Component(merge, "merge_comments.py", "Слияние комментариев\nDOCX + threads.yaml → update", "Язык: Python")
    Component(apply, "apply_comments.py", "Применение комментариев\nthreads.yaml → DOCX", "Язык: Python")
    Component(render, "render_register.py", "Генерация журнала\nthreads.yaml → comments_register.md", "Язык: Python")
    Component(import_, "import_comments.py", "Обратный импорт\nDOCX → append [!COMMENT] к MD", "Язык: Python")
  }

  Container_Ext(yaml, "threads.yaml", "Структурированные\nобсуждения", "Формат: YAML")
  Container_Ext(md, "comments_export.md", "Читаемый формат\nкомментариев", "Формат: Markdown")
  Container_Ext(register, "comments_register.md", "Журнал комментариев\nс таблицами", "Формат: Markdown")
  Container_Ext(docx, "document.docx", "Чистый документ\nбез комментариев", "Формат: DOCX")
  Container_Ext(final, "document_final.docx", "Документ с\nживыми комментариями\nWord", "Формат: DOCX")

  Rel(user, export, "предоставляет\nDOCX с комментариями")
  Rel(export, yaml, "генерирует")
  Rel(export, md, "генерирует")
  Rel(yaml, merge, "обновление\nduplicates")
  Rel(merge, yaml, "обновлённый")
  Rel(yaml, apply, "применяет\nк чистому DOCX")
  Rel(apply, final, "создаёт\nlive comments")
  Rel(yaml, render, "генерирует\njournal")
  Rel(render, register, "создаёт\nMarkdown")
  Rel(import_, docx, "reverse import\n[!COMMENT] blocks")

  UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

## Структура проекта

```
├── text.md                  # Исходный Markdown
├── text_with_comments.md    # Markdown с комментариями
├── text_with_comments.docx  # DOCX с комментариями
├── images/                  # Изображения + диаграммы C4
├── comments/                # Файлы комментариев
│   ├── threads.yaml         # Журнал потоковых обсуждений (YAML)
│   ├── all_comments.json    # Агрегированные комментарии
│   ├── extracted.json       # Сырые аннотации PDF
│   ├── unified.json         # Привязанные комментарии
│   └── *.docx               # Исходные DOCX-файлы
├── scripts/                 # Скрипты пайплайна
│   ├── export_comments_to_md.py  # DOCX -> threads.yaml + MD
│   ├── merge_comments.py         # DOCX + threads.yaml -> обновление
│   ├── apply_comments.py         # threads.yaml -> DOCX с комментариями
│   ├── render_register.py        # threads.yaml -> register.md
│   ├── import_comments.py        # DOCX -> добавление [!COMMENT] в MD
│   └── validate_docx.py          # Валидация структуры DOCX
├── md_mmd_pdf/              # Python-пакет
│   ├── cli.py               # Точка входа CLI (click)
│   ├── config.py            # Загрузчик конфигурации
│   └── commands/            # Реализация команд
│       ├── docx.py          # Генератор DOCX
│       └── extract.py       # Извлекатель комментариев
├── openspec/                # Наборы изменений OpenSpec
│   ├── comments/            # Начальный пайплайн комментариев
│   ├── conversations/       # Разметка комментариев + фильтрация
│   └── comment-register/    # Журнал потоковых обсуждений
├── tests/                   # Набор тестов
│   ├── test_build.py        # Тесты пайплайна сборки
│   ├── test_extract.py      # Тесты извлечения комментариев
│   ├── test_import.py       # Тесты обратного импорта
│   ├── test_merge.py        # Тесты алгоритма слияния
│   ├── test_e2e.py          # Тест полного пайплайна
│   └── test_full_cycle.py   # Полный цикл с эмуляцией Word
├── .github/workflows/       # GitHub Actions
│   ├── docs.yml             # Сборка review + final DOCX
│   └── process-comments.yml # Извлечение комментариев в PR
├── config.yaml              # Конфигурация проекта
├── pyproject.toml           # Конфигурация Python-пакета
└── README.md
```

## Быстрый старт

### Генерация DOCX

```bash
python generate-docx.py
```

### Извлечение комментариев

```bash
md-mmd-pdf extract file1.docx file2.docx -o comments.json
```

## Требования

- Pandoc 3.x
- Python 3.12+ с библиотеками: `python-docx`

## Установка

```bash
pip install -e .
```

## Использование

```bash
# Генерация DOCX
md-mmd-pdf docx -i document.md -o document.docx

# Извлечение комментариев из файлов
md-mmd-pdf extract comments/*.docx -o result.json
```

## OpenSpec документация

Проект использует [OpenSpec](https://github.com/openspec/openspec) для управления изменениями. Артефакты по каждому изменению хранятся в `openspec/changes/`:

| Набор изменений | Описание | Ключевые артефакты |
|---|---|---|
| [comments](openspec/changes/comments/) | Начальный пайплайн комментариев и CLI | proposal, specs, ADR-001…004, threat-model |
| [conversations](openspec/changes/conversations/) | Видимые blockquote-комментарии + Lua-фильтр + обратный импорт | proposal, specs, design, ADR-002, tasks (T-001…T-013), test-specs |
| [comment-register](openspec/changes/comment-register/) | Журнал потоковых обсуждений (threads.yaml) | proposal, design, ADR-005…007, specs, test-specs |

### Архитектура

- [ADR-001](openspec/changes/comments/adr/ADR-001-cli-interface.md) — CLI интерфейс (click)
- [ADR-002](openspec/changes/conversations/adr/ADR-002-comment-markup-and-filtering.md) — Разметка комментариев + Lua-фильтр
- [ADR-003](openspec/changes/comments/adr/ADR-003-error-handling.md) — Обработка ошибок
- [ADR-004](openspec/changes/comments/adr/ADR-004-configuration.md) — Конфигурация
- [ADR-005…007](openspec/changes/comment-register/adr/) — Журнал обсуждений (threads.yaml, мёрж, anchor-текст)

### Спецификации

- [docs-pipeline spec](openspec/changes/conversations/specs/docs-pipeline/spec.md) — FR/NFR для docs-pipeline
- [md-converter spec](openspec/changes/comments/specs/md-converter/spec.md) — FR/NFR для md-converter
- [test-specs](openspec/changes/conversations/test-specs/docs-pipeline/tests.md) — Тестовые кейсы (TC-DOCX-001…)

### Pipeline разработки

```
proposal → specs → design → threat-model → adr
         → api-contract → test-specs → tasks → apply
```

## Пайплайн живых комментариев Word

Генерация реальных аннотаций Word из Markdown-комментариев:

```bash
# 1. Создание чистого DOCX
python generate-docx.py

# 2. Экспорт комментариев в Markdown (из существующего DOCX)
python scripts/export_comments_to_md.py

# 3. Применение комментариев к чистому DOCX
python scripts/apply_comments.py \
    --docx document.docx \
    --comments comments_export.md \
    --output document_final.docx
```

Это создаёт **реальные пузыри комментариев Word** (comments) в полях, а не просто текст.

## Пайплайн потоковых обсуждений

Структурированный журнал комментариев на основе YAML со слиянием, применением и рендерингом:

```bash
# 1. Экспорт комментариев из DOCX с комментариями
python scripts/export_comments_to_md.py \
    --docx review.docx \
    --yaml comments/threads.yaml

# 2. Слияние дополнительных комментариев из обновлённого DOCX
python scripts/merge_comments.py \
    --docx review_updated.docx \
    --yaml comments/threads.yaml

# 3. Применение комментариев к чистому DOCX
python scripts/apply_comments.py \
    --docx document.docx \
    --yaml comments/threads.yaml \
    --output document_final.docx

# 4. Генерация журнала комментариев
python scripts/render_register.py \
    --yaml comments/threads.yaml \
    --output comments_register.md
```

## GitHub Actions

Проект включает GitHub Actions-пайплайн, который автоматически обрабатывает DOCX-файлы в pull requests. При создании PR с файлами комментариев пайплайн:

1. Определяет все DOCX-файлы в PR
2. Извлекает комментарии и авторов
3. Привязывает комментарии к тексту документа
4. Создаёт комментарий в PR с таблицей результатов

## Лицензия

MIT
