# Design: Markdown to PDF/DOCX with Comment Extraction

## Context

Проект решает узкую задачу: автоматизация конвейера Markdown → PDF/DOCX → сбор комментариев → таблица ответов. Это не универсальный конвертер, а специализированный инструмент для рецензирования текстов.

Архитектура построена вокруг CLI-интерфейса с тремя командами (`pdf`, `docx`, `extract`) и YAML-конфигурацией. PDF-генерация завязана на Pandoc + XeLaTeX, DOCX — на python-docx, извлечение комментариев — на pymupdf и python-docx.

## Goals / Non-Goals

**Goals:**
- Конвертация Markdown → PDF с минималистичным оформлением
- Конвертация Markdown → DOCX с сохранением структуры
- Извлечение комментариев из PDF-аннотаций и DOCX-комментариев
- Привязка комментариев к строкам исходного Markdown через anchor-based rebinding
- Объединение комментариев из нескольких файлов в единый JSON
- CLI-интерфейс с конфигурацией через YAML
- GitHub Actions workflow для автоматической обработки PR

**Non-Goals:**
- Поддержка HTML/RTF на входе
- Пакетная обработка сотен документов
- Пользовательские шаблоны LaTeX (только config.yaml)
- REST API или веб-интерфейс
- Работа с PII или внешними интеграциями

## Decisions

### Компонентная архитектура

```
┌─────────────────────────────────────────────────────────┐
│                    CLI Layer (click)                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────────┐  │
│  │  pdf_cmd │  │ docx_cmd │  │  extract_cmd         │  │
│  └────┬─────┘  └────┬─────┘  └──────────┬───────────┘  │
└───────┼──────────────┼───────────────────┼──────────────┘
        │              │                   │
┌───────▼──────┐ ┌─────▼──────┐ ┌─────────▼──────────┐
│  commands/   │ │  commands/ │ │  commands/         │
│    pdf.py    │ │   docx.py  │ │   extract.py       │
└──────────────┘ └────────────┘ └────────────────────┘
        │              │                   │
┌───────▼──────────────▼───────────────────▼──────────────┐
│              Configuration (config.yaml)                 │
│              (paths, fonts, margins, outputs)            │
└─────────────────────────────────────────────────────────┘
```

**Компоненты:**
- `cli.py` — точка входа, парсинг аргументов, загрузка конфига
- `config.py` — загрузчик YAML-конфигурации с fallback на дефолты
- `commands/pdf.py` — обёртка над Pandoc + XeLaTeX
- `commands/docx.py` — генерация DOCX через python-docx
- `commands/extract.py` — извлечение комментариев из PDF/DOCX

### Потоки данных

```mermaid
sequenceDiagram
    participant User as Пользователь
    participant CLI as CLI Layer
    participant Config as config.yaml
    participant PDF as PDF Generator
    participant DOCX as DOCX Generator
    participant Extract as Comment Extractor

    User->>CLI: md-mmd-pdf pdf -i doc.md -o doc.pdf
    CLI->>Config: load_config()
    Config-->>CLI: {markdown_file, pdf_output, ...}
    CLI->>PDF: generate(input, output, style)
    PDF->>PDF: pandoc + xelatex
    PDF-->>CLI: PDF created

    User->>CLI: md-mmd-pdf extract file1.pdf file2.docx
    CLI->>Config: load_config()
    CLI->>Extract: run(files, output)
    Extract->>Extract: extract_pdf_comments()
    Extract->>Extract: extract_docx_comments()
    Extract->>Extract: rebind_comments_to_md()
    Extract-->>CLI: unified.json created
```

### Технологический стек

| Слой | Технология | Обоснование |
|---|---|---|
| CLI | click | Простой, стандартный, поддержка subcommands |
| PDF Generation | Pandoc 3.x + XeLaTeX | Стандарт индустрии, поддержка кириллицы |
| DOCX Generation | python-docx | Нативная работа с .docx, простота |
| PDF Comments | pymupdf | Надёжное извлечение аннотаций, UTF-16BE |
| DOCX Comments | python-docx | Единый стек с генерацией DOCX |
| Configuration | PyYAML | Стандарт для YAML, simple API |
| CI/CD | GitHub Actions | Бесплатно, интеграция с PR |
| Tests | pytest | Стандарт Python, fixtures, parametrize |

### Диаграмма компонентов

```mermaid
graph TB
    subgraph User ["👤 User"]
        CLI[CLI Interface<br/>md-mmd-pdf]
    end

    subgraph Config ["⚙️ Configuration"]
        YAML[config.yaml]
        Defaults[Default Values]
    end

    subgraph Commands ["📦 Commands"]
        PDF[PDF Generator<br/>pandoc + xelatex]
        DOCX[DOCX Generator<br/>python-docx]
        EXTRACT[Comment Extractor<br/>pymupdf + python-docx]
    end

    subgraph Outputs ["📄 Outputs"]
        PDF_OUT[text.pdf]
        DOCX_OUT[text.docx]
        JSON_OUT[unified.json]
        MD_OUT[text_with_comments.md]
    end

    CLI -->|load_config| YAML
    YAML -->|values| CLI
    CLI -->|pdf| PDF
    CLI -->|docx| DOCX
    CLI -->|extract| EXTRACT
    PDF -->|generate| PDF_OUT
    DOCX -->|generate| DOCX_OUT
    EXTRACT -->|aggregate| JSON_OUT
    EXTRACT -->|rebind| MD_OUT

    style User fill:#e1f5fe,stroke:#01579b
    style Config fill:#fff3e0,stroke:#e65100
    style Commands fill:#e8f5e9,stroke:#1b5e20
    style Outputs fill:#fce4ec,stroke:#880e4f
```

### Диаграмма потоков данных (Trust Boundaries)

```mermaid
flowchart TD
    subgraph Untrusted ["🔴 External Inputs"]
        MD[Markdown Source<br/>user-provided]
        PDF_FILE[PDF with Annotations<br/>external reviewer]
        DOCX_FILE[DOCX with Comments<br/>external reviewer]
    end

    subgraph Trusted ["🟢 Trusted Zone"]
        CLI[CLI Layer<br/>input validation]
        Config[Config Loader<br/>YAML parsing]
        PDF_GEN[PDF Generator<br/>pandoc + xelatex]
        DOCX_GEN[DOCX Generator<br/>python-docx]
        EXTRACT[Comment Extractor<br/>pymupdf + python-docx]
        REBIND[Anchor Rebinding<br/>text matching]
    end

    subgraph Outputs ["🟢 Trusted Outputs"]
        PDF_OUT[Generated PDF]
        DOCX_OUT[Generated DOCX]
        JSON_OUT[Unified JSON]
        MD_OUT[Markdown with Comments]
    end

    MD -->|TB-01| CLI
    PDF_FILE -->|TB-02| EXTRACT
    DOCX_FILE -->|TB-03| EXTRACT
    CLI --> PDF_GEN
    CLI --> DOCX_GEN
    CLI --> EXTRACT
    PDF_GEN --> PDF_OUT
    DOCX_GEN --> DOCX_OUT
    EXTRACT --> REBIND
    REBIND --> JSON_OUT
    REBIND --> MD_OUT

    style Untrusted fill:#ffcccc,stroke:#ff0000,stroke-width:2px
    style Trusted fill:#ccffcc,stroke:#00cc00,stroke-width:2px
    style Outputs fill:#ccffcc,stroke:#00cc00,stroke-width:2px
```

## Risks / Trade-offs

- **Риск:** Зависимость от XeLaTeX — тяжёлый стек, требует установки TinyTeX/MiKTeX
  **Митигация:** Чёткая документация по установке, кроссплатформенный скрипт, fallback на DOCX

- **Риск:** Anchor-based rebinding может сломаться при переформатировании
  **Митигация:** Привязка по уникальному тексту, а не по номеру строки; документирование в README

- **Риск:** Фрагментарность кодовой базы (много скриптов в корне)
  **Митигация:** Перемещение dev-скриптов в `scripts/`, чистая структура

- **Риск:** PDF-аннотации из разных источников могут иметь разные кодировки
  **Митигация:** decode_pdf_string() с поддержкой UTF-16BE с BOM, graceful fallback

- **Trade-off:** CLI vs GUI — выбран CLI для простоты интеграции в CI/CD и кроссплатформенности
- **Trade-off:** YAML-конфиг vs CLI-аргументы — конфиг для постоянных настроек, CLI для разовых переопределений

## Migration Plan

1. **Фаза 1:** Текущее состояние — CLI + генерация PDF/DOCX + извлечение комментариев
2. **Фаза 2:** Добавить поддержку пользовательских шаблонов LaTeX (через config.yaml)
3. **Фаза 3:** Пакетная обработка нескольких документов
4. **Фаза 4:** Поддержка HTML на входе (через Pandoc)

## Open Questions

- [ ] Нужно ли поддерживать дополнительные форматы входа (HTML, RTF)?
- [ ] Требуется ли пакетная обработка нескольких документов?
- [ ] Нужна ли поддержка пользовательских шаблонов LaTeX?
- [ ] Стоит ли добавить web-интерфейс для не-технических пользователей?
