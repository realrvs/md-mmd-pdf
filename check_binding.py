from docx import Document
import os
import re

def extract_comment_binding(docx_path):
    """Извлекает комментарии с привязкой к тексту"""
    doc = Document(docx_path)
    comments = list(doc.comments)
    
    results = []
    
    for comment in comments:
        # Ищем, к какому параграфу и run привязан комментарий
        bound_text = ""
        for para_idx, para in enumerate(doc.paragraphs):
            for run_idx, run in enumerate(para.runs):
                xml = run._element.xml
                # Ищем commentReference с нужным ID
                if f'commentReference' in xml:
                    # Извлекаем id из XML
                    match = re.search(r'w:id="(\d+)"', xml)
                    if match and int(match.group(1)) == comment.comment_id:
                        bound_text = para.text.strip()
                        break
            if bound_text:
                break
        
        results.append({
            "author": comment.author,
            "comment_text": comment.text,
            "bound_to": bound_text,
            "initials": comment.initials
        })
    
    return results

docx_path = r"D:\downloads\AI\md-mmd-pdf\test-comments\test1.docx"
results = extract_comment_binding(docx_path)

print("Результат:")
for r in results:
    print(f"  Автор: '{r['author']}'")
    print(f"  Комментарий: '{r['comment_text']}'")
    print(f"  Привязан к: '{r['bound_to']}'")
