## Миграции
- [ ] init-comment-markup: добавить `[!COMMENT]`-разметку в существующие
  документы (scripts/migrate_comments.py)
- [ ] Rollback: `git revert` коммита миграции; разметка обратима, т.к.
  blockquote без маркера трактуется как обычная цитата

## Feature Flags
| Flag | Default | TTL | Связанный FR | Связанный TM |
|---|---|---|---|---|
| `docs.comments_import` | off | 14 дней | FR-004 | TM-01 |
| `docs.final_strip` | on | — | FR-003, NFR-SEC-002 | TM-02 |
| `docs.idempotent_import` | on | — | FR-005 | — |

## Canary Deployment
1. Включить `docs.comments_import` на пилотном документе (1 репозиторий)
2. Проверить импорт 2–3 циклов ревью
3. Расширить на все документы домена `docs-pipeline`
4. Включить `docs.final_strip` глобально после TC-SEC-DOCX-004 (snapshot) зелёный
5. Включить `docs.idempotent_import` после TC-DOCX-011 (идемпотентность) зелёный

## Rollback Plan
1. Выключить feature flags (`docs.comments_import`, `docs.final_strip`, `docs.idempotent_import`)
2. Откатить `reference.docx` к предыдущей версии (git revert)
3. Вернуть CI к одной сборке (review) до стабилизации
4. Удалить блоки `[!COMMENT]` из Markdown через `scripts/migrate_comments.py --revert`
