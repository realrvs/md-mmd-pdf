# md-mmd-pdf

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Pandoc](https://img.shields.io/badge/Pandoc-3.x-blue.svg)](https://pandoc.org/)
[![Python](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![PowerShell](https://img.shields.io/badge/PowerShell-5391FE.svg?logo=powershell&logoColor=white)](https://microsoft.com/powershell)

Convert Markdown to DOCX with automatic comment extraction from DOCX annotations.

## Возможности

- **DOCX generation** from Markdown via Pandoc
- **Comment extraction** from DOCX comments
- **Author extraction** from comments
- **Comment binding** to document text lines
- **Table generation** with comments and responses in Markdown format

## Структура

```
├── text.md                  # Source Markdown
├── text_with_comments.md    # Markdown with comments
├── text_with_comments.docx  # DOCX with comments
├── images/                  # Images
├── comments/                # Comment files
│   ├── text1.docx
│   ├── text2.docx
│   ├── text3.docx           # LibreOffice comments
│   ├── unified.json         # Merged comments
│   └── text3_table.md       # Comment/response table
├── generate-docx.py         # DOCX generation script
├── pyproject.toml           # Python package configuration
└── README.md
```

## Быстрый старт

### Generate DOCX

```bash
python generate-docx.py
```

### Извлечение комментариев

```bash
md-mmd-pdf extract file1.docx file2.docx -o comments.json
```

## Требования

- Pandoc 3.x
- Python 3.12+ with libraries: `python-docx`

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
# Generate DOCX
md-mmd-pdf docx -i document.md -o document.docx

# Extract comments from files
md-mmd-pdf extract comments/*.docx -o result.json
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

The project includes a GitHub Actions workflow that automatically processes DOCX files in pull requests. When you create a PR with comment files, the workflow:

1. Detects all DOCX files in the PR
2. Extracts comments and authors
3. Binds comments to document text
4. Creates a PR comment with a results table

## Лицензия

MIT
