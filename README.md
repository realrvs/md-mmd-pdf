# md-mmd-pdf

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Pandoc](https://img.shields.io/badge/Pandoc-3.x-blue.svg)](https://pandoc.org/)
[![Python](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![PowerShell](https://img.shields.io/badge/PowerShell-5391FE.svg?logo=powershell&logoColor=white)](https://microsoft.com/powershell)
[![LaTeX](https://img.shields.io/badge/LaTeX-008080.svg?logo=latex&logoColor=white)](https://www.latex-project.org/)

Конвертация Markdown в PDF и DOCX с автоматическим извлечением комментариев из аннотаций.

## Возможности

- **Генерация PDF** из Markdown через Pandoc и XeLaTeX
- **Минималистичное оформление** — Arial, заголовки, шапка, оглавление
- **Генерация DOCX** из Markdown с сохранением структуры
- **Извлечение комментариев** из PDF-аннотаций и DOCX-комментариев
- **Извлечение авторов** из обоих форматов
- **Привязка комментариев** к строкам документа (anchor-based rebinding)
- **Генерация таблиц** с комментариями и ответами в Markdown
- **Видимые комментарии в Markdown** — блокquote с маркером `[!COMMENT]`
- **Две сборки из одного источника** — review (с комментариями) и final (без)
- **Lua-фильтр** `strip-comments.lua` для удаления комментариев при final-сборке
- **Обратный импорт** комментариев из DOCX в Markdown (python-docx)
- **Идентификация дубликатов** через хеш author+text

## Структура

```
├── openspec/                # OpenSpec v1.x документация
│   └── changes/
│       ├── comments/        # Плоское извлечение комментариев (реализовано)
│       │   ├── specs/       # FR/NFR требования
│       │   ├── test-specs/  # Тест-кейсы
│       │   ├── adr/         # Архитектурные решения
│       │   ├── design.md    # Архитектура
│       │   ├── threat-model.md
│       │   ├── tasks.md     # T-001…T-050
│       │   └── proposal.md
│       └── conversations/   # Диалоги комментариев (реализовано)
│           ├── specs/       # FR/NFR требования
│           ├── test-specs/  # Тест-кейсы
│           ├── adr/         # ADR-002: разметка + Lua-фильтр
│           ├── ci/          # strip-comments.lua
│           ├── api/         # API-контракт CLI
│           ├── docs/        # reference.docx generator
│           ├── design.md    # Архитектура, потоки, стек
│           ├── threat-model.md
│           ├── tasks.md     # T-001…T-013
│           └── proposal.md
├── text.md                  # Исходный Markdown
├── text.pdf                 # Сгенерированный PDF
├── text_with_comments.md    # Markdown с комментариями
├── text_with_comments.docx  # DOCX с комментариями
├── images/                  # Изображения
├── comments/                # Файлы с комментариями
│   ├── text1.pdf / text1.docx
│   ├── text2.pdf / text2.docx
│   ├── text3.docx           # LibreOffice комментарии
│   ├── unified.json         # Объединённые комментарии
│   └── text3_table.md       # Таблица комментарий/ответ
├── scripts/                 # Вспомогательные скрипты
│   ├── migrate_comments.py  # Мигратор HTML→[!COMMENT] разметки
│   ├── import_comments.py   # Обратный импорт из DOCX в Markdown
│   ├── validate_docx.py     # Валидация структуры DOCX
│   └── generate_reference_docx.py  # Генерация reference.docx
├── generate.sh              # Кроссплатформенная генерация PDF
├── generate-pdf.ps1         # PowerShell-скрипт генерации PDF
├── generate-docx.py         # Генерация DOCX
├── process_comments.py      # Обработка комментариев
├── style.tex                # Стили оформления LaTeX
├── md_mmd_pdf/              # Python-пакет
│   ├── cli.py               # CLI-интерфейс
│   ├── config.py            # Загрузчик конфигурации
│   └── commands/            # Команды
├── tests/                   # Unit-тесты (32 теста)
├── pyproject.toml           # Конфигурация Python-пакета
└── README.md
```

## Быстрый старт

### Генерация PDF

```bash
./generate.sh
# или с опциями
./generate.sh -i input.md -o output.pdf -s style.tex
```

### Генерация DOCX

```bash
python generate-docx.py
```

### Извлечение комментариев

```bash
md-mmd-pdf extract file1.pdf file2.docx -o comments.json
```

## Требования

- Pandoc 3.x
- TinyTeX / MiKTeX (XeLaTeX)
- Python 3.12+ с библиотеками: `pymupdf`, `python-docx`

## Платформы

| Функция | Windows | Linux | macOS |
|---------|---------|-------|-------|
| Генерация PDF | ✅ | ✅ | ✅ |
| Генерация DOCX | ✅ | ✅ | ✅ |
| Извлечение комментариев | ✅ | ✅ | ✅ |

> **Важно:** для генерации PDF требуется XeLaTeX (TinyTeX или MiKTeX).
> На Linux/macOS Arial нужно установить отдельно:
> - **Linux:** `sudo apt install fonts-mscorefonts-installer`
> - **macOS:** скачайте шрифт и поместите в `~/Library/Fonts/`

## Установка

```bash
pip install -e .
```

Или через requirements.txt:

```bash
pip install -r requirements.txt
```

## Конфигурация

Создайте `config.yaml` для изменения настроек без правки кода:

```yaml
markdown_file: "document.md"
pdf_output: "output.pdf"
docx_output: "output.docx"
latex_style: "style.tex"
fonts:
  main: "Arial"
  mono: "Consolas"
  size: 12
margins:
  top: 25
  bottom: 25
  left: 20
  right: 20
```

CLI поддерживает параметр `-c` для указания своего конфига:

```bash
md-mmd-pdf pdf -c my-config.yaml
```

## Использование

```bash
# Генерация PDF
md-mmd-pdf pdf -i document.md -o document.pdf

# Генерация DOCX
md-mmd-pdf docx -i document.md -o document.docx

# Извлечение комментариев из файлов
md-mmd-pdf extract comments/*.pdf comments/*.docx -o result.json
```

## Тесты

```bash
python -m pytest tests/ -v
```

50 unit-тестов покрывают:
- CLI-интерфейс (4 теста)
- Конфигурацию (7 тестов)
- Извлечение комментариев из PDF/DOCX (10 тестов)
- Graceful fallback и anchor-based rebinding (11 тестов)
- Сборку review/final DOCX (6 тестов)
- Обратный импорт из DOCX (5 тестов)
- Безопасность и валидацию DOCX (7 тестов)

## Конвертация Markdown → DOCX (conversations)

Пайплайн для работы с комментариями заказчика:

### Маркировка комментариев

Комментарии хранятся в Markdown как blockquote с маркером `[!COMMENT]`:

```markdown
> [!COMMENT] Иванов И.И., 2024-06-10
> Предлагаю изменить формулировку в этом абзаце.
>
> Статус: открыт
```

### Две сборки из одного источника

| Job | Описание |
|---|---|
| `build:review` | DOCX со всеми комментариями (для ревью заказчиком) |
| `build:final` | DOCX без комментариев (через Lua-фильтр) |

### Обратный импорт

```bash
python scripts/import_comments.py --docx review.docx --md document.md
```

- Извлекает «живые» комментарии из `word/comments.xml`
- Дописывает их в Markdown как новые блоки `[!COMMENT]`
- Привязка к ближайшему заголовку
- Дедупликация по хешу author+text (идемпотентность)
- `--dry-run` — показать без записи

### Валидация

```bash
python scripts/validate_docx.py file.docx
```

Проверяет: валидный ZIP, наличие `word/comments.xml`, корректность XML.

### Миграция

```bash
python scripts/migrate_comments.py existing.md [--dry-run] [--date YYYY-MM-DD]
```

Конвертирует HTML-комментарии `<!-- Автор: текст -->` в формат `[!COMMENT]`.

## GitHub Actions

В проекте есть GitHub Actions workflow, который автоматически обрабатывает PDF и DOCX файлы в pull requests. При создании PR с файлами комментариев workflow:

1. Находит все PDF и DOCX файлы в PR
2. Извлекает комментарии и авторов
3. Привязывает комментарии к тексту документа
4. Создаёт комментарий в PR с таблицей результатов

## Поведение на краевых случаях

- **PDF без аннотаций** — создаётся пустая таблица, ошибок нет
- **DOCX без комментариев** — создаётся пустая таблица, ошибок нет
- **Вложенные аннотации** — извлекаются все аннотации на странице
- **Файл не найден** — выводится предупреждение, обработка продолжается
- **Пустой PDF/DOCX** — создаётся пустая таблица, ошибок нет
- **Файл открыт в другом процессе** — выводится ошибка чтения, обработка продолжается

## Лицензия

MIT
