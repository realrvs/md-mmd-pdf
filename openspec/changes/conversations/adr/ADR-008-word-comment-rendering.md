# ADR-008: на чём проверены живые комментарии Word

**Status:** accepted
**Date:** 2026-12-12
**Supersedes:** none
**Depends-on:** ADR-002

## Context

`apply_comments.py` создаёт аннотации Word через `python-docx`.
Заказчик открывает `document_final.docx` в своём Word.
Разные версии Word/LibreOffice рендерят пузыри по-разному.
README не говорит, на чём проверялось.

## Decision

Пузыри комментариев проверяются только на реальном
`.docx`, сохранённом из Word 365 (версия ≥ 2402),
и из LibreOffice 24.8. Эмуляция (самосгенерированный
документ) не считается проверкой.

Фикстура `tests/fixtures/word365_comment.docx` обязана
содержать аннотацию, созданную в реальном Word, а не
сгенерированную через `python-docx`.

## Consequences

- `tests/fixtures/word365_comment.docx` обязателен; без него
  `test_real_word_comment.py` падает.
- `tests/test_strip_comments.py` проверяет Lua-фильтр
  (ADR-002) — падает, если фильтр сломан.
- Поддержка Word < 2402 не обещается; это записано в README.
- Если заказчик на LibreOffice — отдельный прогон на нём,
  не «проверено на Word».
- `test_full_cycle.py` использует реальную фикстуру,
  а не сгенерированный документ.
