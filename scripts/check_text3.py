from docx import Document
import json
import os

docx_path = r"D:\downloads\AI\md-mmd-pdf\comments\text3.docx"

doc = Document(docx_path)

comments = list(doc.comments)
print(f"Комментариев: {len(comments)}")

for i, comment in enumerate(comments):
    print(f"\n--- Комментарий {i+1} ---")
    print(f"  Автор: '{comment.author}'")
    print(f"  Текст: '{comment.text}'")
    print(f"  ID: {comment.comment_id}")
    
    # Привязываем к тексту
    for para in doc.paragraphs:
        for run in para.runs:
            if f'w:commentReference' in run._element.xml and str(comment.comment_id) in run._element.xml:
                if para.text.strip():
                    print(f"  Привязан к: '{para.text.strip()}'")

# Сохраняем для анализа
with open(r"D:\downloads\AI\md-mmd-pdf\comments\text3_raw.json", "w", encoding="utf-8") as f:
    data = []
    for c in comments:
        data.append({
            "author": c.author,
            "text": c.text,
            "id": c.comment_id
        })
    json.dump(data, f, ensure_ascii=False, indent=2)
