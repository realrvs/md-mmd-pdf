import zipfile
import os
from datetime import datetime

def create_docx_with_comment(docx_path, comment_text, author_name, initials="АИ"):
    """Создаёт DOCX с комментарием через ZIP/XML"""
    
    # Создаём минимальный DOCX
    with zipfile.ZipFile(docx_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        # [Content_Types].xml
        zf.writestr('[Content_Types].xml', '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/comments.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml"/>
  <Override PartName="/word/_rels/document.xml.rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
</Types>''')
        
        # _rels/.rels
        zf.writestr('_rels/.rels', '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>''')
        
        # word/_rels/document.xml.rels
        zf.writestr('word/_rels/document.xml.rels', '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments" Target="comments.xml"/>
</Relationships>''')
        
        # word/document.xml
        zf.writestr('word/document.xml', f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <w:p>
      <w:r>
        <w:t>Тестовый документ</w:t>
      </w:r>
    </w:p>
    <w:p>
      <w:r>
        <w:t>Это строка для комментария</w:t>
        <w:commentReference w:id="0" xmlns="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>
      </w:r>
    </w:p>
    <w:p>
      <w:r>
        <w:t>Ещё один текст</w:t>
      </w:r>
    </w:p>
  </w:body>
</w:document>''')
        
        # word/comments.xml
        zf.writestr('word/comments.xml', f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:comments xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:comment w:id="0" w:author="{author_name}" w:initials="{initials}">
    <w:p>
      <w:r>
        <w:t>{comment_text}</w:t>
      </w:r>
    </w:p>
  </w:comment>
</w:comments>''')

    print(f"Создан: {docx_path} с комментарием '{comment_text}' от '{author_name}'")

# Создаём тестовые файлы
output_dir = r"D:\downloads\AI\md-mmd-pdf\test-comments"
os.makedirs(output_dir, exist_ok=True)

create_docx_with_comment(
    os.path.join(output_dir, "test1.docx"),
    "Убрать этот абзац",
    "Анна Иванова",
    "АИ"
)

create_docx_with_comment(
    os.path.join(output_dir, "test2.docx"),
    "Добавить ссылку на источник",
    "Пётр Сидоров",
    "ПС"
)

print("\nВсе DOCX файлы созданы!")
