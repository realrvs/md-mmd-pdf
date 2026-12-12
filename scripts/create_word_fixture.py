"""Создаёт минимальный .docx с comments.xml для тестов.

НЕ использовать как фикстуру для ADR-008 — это не реальный Word.
Создаёт placeholder, чтобы CI мог запуститься.
Заменить на tests/fixtures/word365_comment.docx из реального Word 365.
"""

import zipfile
import pathlib


def create_minimal_docx_with_comments(path: pathlib.Path) -> None:
    """Создать минимальный .docx с empty comments.xml."""
    path.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        # [Content_Types].xml
        zf.writestr(
            "[Content_Types].xml",
            """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/comments.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml"/>
</Types>""",
        )

        # _rels/.rels
        zf.writestr(
            "_rels/.rels",
            """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>""",
        )

        # word/_rels/document.xml.rels
        zf.writestr(
            "word/_rels/document.xml.rels",
            """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments" Target="comments.xml"/>
</Relationships>""",
        )

        # word/document.xml
        zf.writestr(
            "word/document.xml",
            """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p>
      <w:r><w:t>Test paragraph</w:t></w:r>
    </w:p>
  </w:body>
</w:document>""",
        )

        # word/comments.xml — пустой, но существует
        zf.writestr(
            "word/comments.xml",
            """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:comments xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
</w:comments>""",
        )


if __name__ == "__main__":
    path = pathlib.Path("tests/fixtures/word365_comment_placeholder.docx")
    create_minimal_docx_with_comments(path)
    print(f"Created: {path}")
    print("WARNING: this is NOT a real Word file. Replace with tests/fixtures/word365_comment.docx from Word 365.")
