"""
Тесты безопасности для DOCX-пайплайна.

Покрытие:
- TC-010: Валидация импортируемого DOCX
- TC-011: Snapshot-тест фильтрации
- TC-012: Линт Lua-фильтра
"""

import hashlib
import subprocess
import zipfile
from pathlib import Path

import pytest


IMPORT_SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "import_comments.py"
VALIDATE_SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "validate_docx.py"
LUA_FILTER = Path(__file__).resolve().parent.parent / \
    "openspec" / "changes" / "conversations" / "ci" / "strip-comments.lua"


class TestDocxValidation:
    """TC-010: Валидация импортируемого DOCX"""

    def test_validate_valid_docx(self, tmp_path: Path) -> None:
        """Валидный DOCX проходит валидацию"""
        docx = tmp_path / "valid.docx"
        with zipfile.ZipFile(docx, 'w') as zf:
            zf.writestr('word/comments.xml', '''<?xml version="1.0"?>
<w:comments xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:comment w:id="0" w:author="Test" w:date="2024-06-10">
    <w:p><w:r><w:t>Comment</w:t></w:r></w:p>
  </w:comment>
</w:comments>''')
            zf.writestr('word/document.xml', '<w:document></w:document>')

        result = subprocess.run(
            ['python', str(VALIDATE_SCRIPT), str(docx)],
            capture_output=True, text=True
        )

        assert result.returncode == 0
        assert 'OK' in result.stdout

    def test_validate_invalid_zip(self, tmp_path: Path) -> None:
        """Невалидный ZIP возвращает ошибку"""
        docx = tmp_path / "invalid.docx"
        docx.write_text("not a zip", encoding='utf-8')

        result = subprocess.run(
            ['python', str(VALIDATE_SCRIPT), str(docx)],
            capture_output=True, text=True
        )

        assert result.returncode != 0
        assert 'invalid' in result.stderr.lower() or 'error' in result.stderr.lower()

    def test_validate_no_comments_xml(self, tmp_path: Path) -> None:
        """DOCX без comments.xml возвращает ошибку"""
        docx = tmp_path / "no_comments.docx"
        with zipfile.ZipFile(docx, 'w') as zf:
            zf.writestr('word/document.xml', '<w:document></w:document>')

        result = subprocess.run(
            ['python', str(VALIDATE_SCRIPT), str(docx)],
            capture_output=True, text=True
        )

        assert result.returncode != 0
        assert 'comments.xml' in result.stderr.lower()

    def test_validate_broken_xml(self, tmp_path: Path) -> None:
        """DOCX с битым XML comments.xml возвращает ошибку"""
        docx = tmp_path / "broken.docx"
        with zipfile.ZipFile(docx, 'w') as zf:
            zf.writestr('word/comments.xml', '<broken><xml>')
            zf.writestr('word/document.xml', '<w:document></w:document>')

        result = subprocess.run(
            ['python', str(VALIDATE_SCRIPT), str(docx)],
            capture_output=True, text=True
        )

        assert result.returncode != 0
        assert 'xml' in result.stderr.lower() or 'error' in result.stderr.lower()


class TestFilterSnapshot:
    """TC-011: Snapshot-тест фильтрации"""

    def test_filter_removes_all_comments(self, tmp_path: Path) -> None:
        """Lua-фильтр удаляет все блоки [!COMMENT]"""
        md_content = (
            "# Title\n\n"
            "Text before.\n\n"
            "> [!COMMENT] Author1, 2024-06-10\n"
            "> Comment 1.\n"
            ">\n"
            "> Статус: открыт\n\n"
            "> [!COMMENT] Author2, 2024-06-11\n"
            "> Comment 2.\n"
            ">\n"
            "> Статус: решён\n\n"
            "## Section\n\n"
            "More text.\n\n"
            "> [!COMMENT] Author3, 2024-06-12\n"
            "> Comment 3.\n"
            ">\n"
            "> Статус: открыт\n\n"
            "End.\n"
        )
        md_file = tmp_path / "snapshot.md"
        md_file.write_text(md_content, encoding='utf-8')

        result = subprocess.run(
            ['pandoc', str(md_file), '--lua-filter', str(LUA_FILTER), '-t', 'json'],
            capture_output=True, text=True
        )

        assert result.returncode == 0

        import json
        doc = json.loads(result.stdout)

        # Проверка: ни один блок не содержит [!COMMENT]
        def check_blocks(blocks):
            for block in blocks:
                block_text = json.dumps(block, ensure_ascii=False)
                assert '[!COMMENT]' not in block_text, \
                    f"Comment block not removed: {block.get('t')}"
                if 'content' in block:
                    check_blocks(block['content'])

        check_blocks(doc.get('blocks', []))

        # Проверка: основной текст сохранён
        all_text = json.dumps(doc, ensure_ascii=False)
        assert 'Text' in all_text
        assert 'before' in all_text
        assert 'Section' in all_text
        assert 'More' in all_text
        assert 'End' in all_text


class TestLuaLint:
    """TC-012: Линт Lua-фильтра"""

    def test_lua_filter_exists(self) -> None:
        """Lua-фильтр существует"""
        assert LUA_FILTER.exists(), f"Lua filter not found: {LUA_FILTER}"

    def test_lua_filter_not_empty(self) -> None:
        """Lua-фильтр не пустой"""
        content = LUA_FILTER.read_text(encoding='utf-8')
        assert len(content) > 0
        assert 'function' in content

    @pytest.mark.skip(reason="luacheck not installed in CI")
    def test_lua_lint_passes(self) -> None:
        """TC-012: luacheck не находит ошибок в Lua-фильтре"""
        result = subprocess.run(
            ['luacheck', str(LUA_FILTER)],
            capture_output=True, text=True
        )
        assert result.returncode == 0, \
            f"Luacheck errors:\n{result.stdout}\n{result.stderr}"
