## 1. Выбор методологии
- **Выбрано:** Baseline (минимальный)
- **Обоснование:** `security_context: {"baseline": true}` — внутренний
  docs-пайплайн, не обрабатывает PII/секреты/регуляторику, нет
  AI/LLM-компонентов, нет внешних интеграций с чувствительными данными.
- **Отвергнутые альтернативы:**
  - STRIDE — избыточен: нет аутентификации, интеграций, сетевых границ
  - OWASP LLM — не применим: AI-компонентов нет
  - LINDDUN — не применим: PII не обрабатывается
- **Скоуп:** CI-пайплайн сборки DOCX и скрипт импорта комментариев

## 2. Активы и классификация данных
| Актив | Класс данных | Компонент | Владелец |
|---|---|---|---|
| Markdown-источник | internal | git repo | docs-team |
| review/final DOCX | internal | CI artifacts | docs-team |
| Комментарии заказчика | internal | Markdown + DOCX | docs-team |

## 3. Границы доверия (Trust Boundaries)
| ID | Граница | Откуда -> Куда | Контроль безопасности |
|----|---------|---------------|----------------------|
| TB-01 | Git push -> CI | contributor -> runner | branch protection, review |
| TB-02 | Возвращённый DOCX -> импорт | external file -> repo | ручная проверка PR, валидация формата |
| TB-03 | CI artifacts -> заказчик | runner -> external | access control на artifacts |

## 4. Визуализация потоков данных (цветовая кодировка)
**Легенда:**
- 🟢 **Trusted** — компоненты под нашим контролем
- 🔴 **Untrusted** — внешние источники ввода
- 🟡 **Boundary / Gateway** — точки пересечения границ

```mermaid
flowchart TD
    subgraph Untrusted [🔴 Untrusted Zone]
        Customer[Возвращённый DOCX<br/>с комментариями]
    end
    subgraph Boundary [🟡 Trust Boundary Gateways]
        PR[PR review +<br/>валидация формата]
        CI[CI runner]
    end
    subgraph Trusted [🟢 Trusted Zone]
        Repo[(Git repo<br/>Markdown)]
        Build[Pandoc build]
    end
    Customer -->|TB-02| PR
    PR --> Repo
    Repo -->|TB-01| CI
    CI --> Build
    Build -->|TB-03| Artifacts[review/final DOCX]

    style Untrusted fill:#ffcccc,stroke:#ff0000,stroke-width:2px
    style Boundary fill:#fff2cc,stroke:#ffcc00,stroke-width:2px
    style Trusted fill:#ccffcc,stroke:#00cc00,stroke-width:2px
```

## 5. Матрица угроз
> Методология Baseline — категории упрощённые (Supply / Integrity /
> Availability), по одной на класс.

| ID | Категория | Угроза | Вектор | Актив | TB | Уровень | Контроль | Requirement |
|----|-----------|--------|--------|-------|----|--------|----------|-------------|
| TM-01 | Supply | Вредоносный/битый DOCX при импорте | возвращённый файл | Repo | TB-02 | Medium | валидация формата, ручной PR-review | NFR-SEC-001 |
| TM-02 | Integrity | Потеря комментариев при фильтрации | strip-comments.lua | Markdown | TB-01 | Medium | snapshot-тест diff review/final | NFR-SEC-002 |
| TM-03 | Availability | Падение CI из-за невалидного Lua-фильтра | коммит | CI | TB-01 | Low | линт Lua в pre-commit | NFR-SEC-003 |

## 6. Требования безопасности (-> в spec.md и design.md)
| Requirement | Описание | Покрывает TM | Метрика / verify |
|-------------|----------|--------------|------------------|
| NFR-SEC-001 | Валидация структуры импортируемого DOCX (`word/comments.xml`, схема) | TM-01 | 100% импортов проходят валидатор; TC-SEC-DOCX-001 |
| NFR-SEC-002 | Snapshot-тест: final-DOCX содержит 0 блоков `[!COMMENT]` и весь остальной текст | TM-02 | diff = 0; TC-SEC-DOCX-004 |
| NFR-SEC-003 | Линт Lua-фильтра в pre-commit и CI | TM-03 | 0 невалидных фильтров в main; TC-SEC-DOCX-005 |

## 7. Влияние на ADR
- ADR-кандидат: формат валидации импортируемого DOCX (NFR-SEC-001)
- ADR-кандидат: стратегия snapshot-тестирования DOCX (NFR-SEC-002)