"""Исполняемый test-spec для ADR-002 (Lua-фильтр strip-comments).

Проверяет, что Lua-фильтр удаляет все [!COMMENT] блоки из DOCX.
Если фильтр сломан/удалён/переименован — тест падает с именем ADR.

Фикстура: tests/fixtures/text_with_comments.md — реальный Markdown
с одним [!COMMENT] блоком, не сгенерированный в тесте.
"""

import subprocess
import pathlib


def test_strip_comments_removes_comment_blocks():
    """ADR-002: Lua-фильтр обязан удалить [!COMMENT] из тела DOCX."""
    md = pathlib.Path("tests/fixtures/text_with_comments.md")
    docx = pathlib.Path("tests/out/text_stripped.docx")
    docx.parent.mkdir(exist_ok=True)

    r = subprocess.run(
        [
            "pandoc", str(md),
            "--lua-filter=openspec/changes/conversations/ci/strip-comments.lua",
            "--output", str(docx),
            "--standalone",
        ],
        capture_output=True, text=True,
    )
    assert r.returncode == 0, (
        f"ADR-002: pandoc failed: {r.stderr}"
    )

    # Фильтр обязан удалить [!COMMENT] из тела документа.
    # DOCX — это ZIP, проверяем comments.xml и document.xml.
    import zipfile
    with zipfile.ZipFile(docx) as zf:
        doc_xml = zf.read("word/document.xml").decode("utf-8")
        assert "[!COMMENT]" not in doc_xml, (
            "ADR-002: [!COMMENT] найден в final DOCX — фильтр не сработал"
        )
