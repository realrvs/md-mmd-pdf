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

```plantuml
@startuml C4-System-Context
!theme plain
skinparam backgroundColor white
skinparam rectangle {
    BackgroundColor white
    BorderColor #333333
    BorderThickness 2
    RoundCorner 10
}
skinparam actor {
    BackgroundColor white
    BorderColor #333333
    BorderThickness 2
}
skinparam database {
    BackgroundColor #f1f8e9
    BorderColor #388e3c
    BorderThickness 2
}
skinparam component {
    BackgroundColor #e3f2fd
    BorderColor #1976d2
    BorderThickness 2
    RoundCorner 10
}
skinparam arrowColor #333333
skinparam linetype ortho

title C4 System Context Diagram - md-mmd-pdf

actor User as "Author / Reviewer" as U
rectangle "md-mmd-pdf\nComment & Document Pipeline" as SYSTEM

rel -right-> U "Reviews comments\nGenerates documents"
U -right-> SYSTEM "markdown, docx, yaml"

rectangle "Pandoc 3.x" as PANDOC
rectangle "GitHub API" as GITHUB
database "File System\n(DOCX, PDF, YAML,\nMarkdown, JSON, Lua)" as FS

rel -up-> PANDOC "Markdown -> DOCX/PDF"
rel -down-> GITHUB "Post PR comments"
rel -down-> FS "Read/Write files"

rel -right-> U "CLI: md-mmd-pdf\nSubcommands: pdf, docx,\nextract, import"
@enduml
```

### Контейнеры (Уровень 2)

```plantuml
@startuml C4-Containers
!theme plain
skinparam backgroundColor white
skinparam rectangle {
    BackgroundColor white
    BorderColor #333333
    BorderThickness 2
    RoundCorner 10
}
skinparam actor {
    BackgroundColor white
    BorderColor #333333
    BorderThickness 2
}
skinparam database {
    BackgroundColor #f1f8e9
    BorderColor #388e3c
    BorderThickness 2
}
skinparam component {
    BackgroundColor #e3f2fd
    BorderColor #1976d2
    BorderThickness 2
    RoundCorner 10
}
skinparam arrowColor #333333
skinparam linetype ortho

title C4 Container Diagram - md-mmd-pdf

actor User as "Author /\nReviewer" as U

rectangle "CLI Layer\nPython/click" as CLI
database "Markdown\nSource" as MD
database "DOCX\nDocuments" as DOCX
database "YAML\n(threads.yaml)" as YAML
database "JSON\n(comments)" as JSON
database "Lua\nFilter" as LUA

rectangle "Pandoc 3.x" as PANDOC

U -right-> CLI "md-mmd-pdf\nextract, docx,\npdf, import"

CLI -down-> MD "text.md"
CLI -down-> DOCX "review.docx\nfinal.docx"
CLI -down-> YAML "comments/\nthreads.yaml"
CLI -down-> JSON "comments/\nunified.json"

CLI -right-> PANDOC "Markdown -> DOCX/PDF"

PANDOC -down-> DOCX "review.docx\n(with comments)"
PANDOC -down-> DOCX "final.docx\n(comments stripped)"

CLI -down-> LUA "strip-comments.lua"

@enduml
```

### Компоненты (Уровень 3)

```plantuml
@startuml C4-Components
!theme plain
skinparam backgroundColor white
skinparam rectangle {
    BackgroundColor white
    BorderColor #333333
    BorderThickness 2
    RoundCorner 10
}
skinparam actor {
    BackgroundColor white
    BorderColor #333333
    BorderThickness 2
}
skinparam database {
    BackgroundColor #f1f8e9
    BorderColor #388e3c
    BorderThickness 2
}
skinparam component {
    BackgroundColor #e3f2fd
    BorderColor #1976d2
    BorderThickness 2
    RoundCorner 10
}
skinparam arrowColor #333333
skinparam linetype ortho

title C4 Component Diagram - docs-pipeline

actor User as "Author /\nReviewer" as U

rectangle "docs-pipeline" as PIPELINE

component "export_comments_to_md.py" as EXPORT
component "merge_comments.py" as MERGE
component "apply_comments.py" as APPLY
component "render_register.py" as RENDER
component "import_comments.py" as IMPORT

database "threads.yaml" as YAML
database "comments_export.md" as MD
database "comments_register.md" as REGISTER
database "document.docx" as DOCX
database "document_final.docx" as FINAL

U -right-> EXPORT "DOCX с комментариями"
EXPORT -down-> YAML "structured threads"
EXPORT -down-> MD "human-readable"

YAML -right-> MERGE "update + add entries"
MERGE -down-> YAML "updated threads"

YAML -down-> APPLY "apply to clean DOCX"
APPLY -right-> FINAL "DOCX с живыми\nкомментариями Word"

YAML -down-> RENDER "generate register"
RENDER -right-> REGISTER "Markdown journal"

IMPORT -down-> DOCX "reverse import\n[!COMMENT] blocks"

@enduml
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
