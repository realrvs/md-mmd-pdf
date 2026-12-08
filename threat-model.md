# Threat Model: md-mmd-pdf

## 1. Выбор методологии
- **Выбрано:** Baseline (минимальный Threat Model)
- **Обоснование:** `security_context: {"baseline": true}` — проект не работает с персональными данными, секретами или внешними интеграциями. Обрабатывает только локальные файлы Markdown/PDF/DOCX. Нет аутентификации, нет API, нет сетевых запросов.
- **Отвергнутые альтернативы:**
  - STRIDE — избыточен для локального CLI-инструмента без сетевых компонентов
  - OWASP LLM — нет LLM/AI-компонентов
  - LINDDUN — нет работы с PII или регуляторных требований приватности
- **Скоуп:** Все компоненты проекта: CLI, генерация PDF/DOCX, извлечение комментариев, GitHub Actions workflow

## 2. Активы и классификация данных

| Актив | Класс данных | Компонент | Владелец |
|---|---|---|---|
| Markdown-файл | internal | CLI → PDF/DOCX generator | автор документа |
| PDF с аннотациями | internal | PDF comment extractor | рецензент |
| DOCX с комментариями | internal | DOCX comment extractor | рецензент |
| unified.json | internal | Comment aggregator | автор документа |
| config.yaml | internal | Configuration loader | автор документа |

## 3. Границы доверия (Trust Boundaries)

| ID | Граница | Откуда → Куда | Контроль безопасности |
|----|---------|---------------|----------------------|
| TB-01 | User Input → CLI | untrusted → trusted | input validation, file existence check |
| TB-02 | PDF Annotations → Extractor | external → trusted | pymupdf sandbox, graceful error handling |
| TB-03 | DOCX Comments → Extractor | external → trusted | python-docx error handling |

## 4. Визуализация потоков данных (цветовая кодировка)

**Легенда:**
- 🟢 **Trusted** — компоненты под нашим контролем
- 🔴 **Untrusted** — внешние источники ввода
- 🟡 **Boundary / Gateway** — точки пересечения границ

```mermaid
flowchart TD
    subgraph Untrusted ["🔴 Untrusted Zone"]
        MD[Markdown Source<br/>user-provided]
        PDF_FILE[PDF with Annotations<br/>external reviewer]
        DOCX_FILE[DOCX with Comments<br/>external reviewer]
    end

    subgraph Boundary ["🟡 Trust Boundary Gateways"]
        CLI[CLI Input Validation<br/>file existence + format check]
        Extract[Comment Extractor<br/>graceful error handling]
    end

    subgraph Trusted ["🟢 Trusted Zone"]
        Config[Config Loader<br/>YAML parsing]
        PDF_GEN[PDF Generator<br/>pandoc + xelatex]
        DOCX_GEN[DOCX Generator<br/>python-docx]
        REBIND[Anchor Rebinding<br/>text matching]
    end

    subgraph Outputs ["🟢 Trusted Outputs"]
        PDF_OUT[Generated PDF]
        DOCX_OUT[Generated DOCX]
        JSON_OUT[Unified JSON]
    end

    MD -->|TB-01| CLI
    PDF_FILE -->|TB-02| Extract
    DOCX_FILE -->|TB-03| Extract
    CLI --> PDF_GEN
    CLI --> DOCX_GEN
    CLI --> Extract
    Extract --> REBIND
    PDF_GEN --> PDF_OUT
    DOCX_GEN --> DOCX_OUT
    REBIND --> JSON_OUT

    style Untrusted fill:#ffcccc,stroke:#ff0000,stroke-width:2px
    style Boundary fill:#fff2cc,stroke:#ffcc00,stroke-width:2px
    style Trusted fill:#ccffcc,stroke:#00cc00,stroke-width:2px
    style Outputs fill:#ccffcc,stroke:#00cc00,stroke-width:2px
```

## 5. Матрица угроз

| ID | Категория | Угроза | Вектор | Актив | TB | Уровень | Контроль | Requirement |
|----|-----------|--------|--------|-------|----|--------|----------|-------------|
| TM-01 | Integrity | Malformed PDF crashes extractor | external PDF file | PDF annotations | TB-02 | Low | graceful error handling, try/except | NFR-SEC-001 |
| TM-02 | Integrity | Malformed DOCX crashes extractor | external DOCX file | DOCX comments | TB-03 | Low | graceful error handling, try/except | NFR-SEC-002 |
| TM-03 | Availability | Missing XeLaTeX blocks PDF generation | system environment | PDF output | TB-01 | Medium | clear error message with installation instructions | NFR-001 |

## 6. Требования безопасности (→ в spec.md)

| Requirement | Описание | Покрывает TM | Метрика / verify |
|-------------|----------|--------------|------------------|
| NFR-SEC-001 | Graceful handling of malformed PDF files | TM-01 | 0 crashes on malformed input; тест TC-SEC-001 |
| NFR-SEC-002 | Graceful handling of malformed DOCX files | TM-02 | 0 crashes on malformed input; тест TC-SEC-002 |
| NFR-SEC-003 | No network requests during processing | TM-03 | 0 outgoing connections; тест TC-SEC-003 |

## 7. Влияние на ADR

> Какие архитектурные решения должны быть приняты/пересмотрены по итогам TM.

- ADR-кандидат: выбор стратегии обработки ошибок (try/except vs input validation) — NFR-SEC-001, NFR-SEC-002
- ADR-кандидат: стратегия документирования требований к установке зависимостей — NFR-SEC-003
