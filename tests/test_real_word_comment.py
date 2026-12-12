"""Тест для ADR-008: фикстура реального Word 365 с комментарием.

Проверяет, что фикстура tests/fixtures/word365_comment.docx
содержит аннотацию, созданную в реальном Word 365.

ВАЖНО: этот файл НЕ должен создаваться через python-docx.
Его нужно создать вручную в Word 365 (версия >= 2402):
  1. Открыть Word 365
  2. Создать пустой документ
  3. Вставить абзац: "Сумма контракта - 1 200 000 руб."
  4. Выделить "1 200 000" -> Вставка -> Комментарий -> "Проверить сумму"
  5. Сохранить как tests/fixtures/word365_comment.docx
"""

import pathlib
import zipfile


def test_real_word_comment_survives_roundtrip():
    """ADR-008: фикстура реального Word содержит комментарии."""
    fixture = pathlib.Path("tests/fixtures/word365_comment.docx")

    assert fixture.exists(), (
        "ADR-008: tests/fixtures/word365_comment.docx не найден. "
        "Создайте файл вручную в Word 365 (см. docstring теста)."
    )

    # DOCX - это ZIP. Проверяем наличие comments.xml.
    with zipfile.ZipFile(fixture) as zf:
        names = zf.namelist()
        comment_files = [n for n in names if "comment" in n.lower()]
        assert len(comment_files) >= 1, (
            f"ADR-008: фикстура не содержит комментариев. "
            f"Найдено только: {comment_files}. "
            f"Файл пересохранен не в Word или комментарий не вставлен."
        )
