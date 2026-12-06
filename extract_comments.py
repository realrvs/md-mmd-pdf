import pymupdf  # PyMuPDF
import json
import os

def extract_comments_from_pdf(pdf_path):
    """Извлекает все комментарии (аннотации) из PDF файла"""
    doc = pymupdf.open(pdf_path)
    comments = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        annots = page.annots()
        
        if annots:
            for annot in annots:
                rect = annot.rect
                comment_data = {
                    "page": page_num + 1,
                    "type": annot.type[1],  # Тип аннотации (Text, Highlight, etc.)
                    "content": annot.info.get("content", ""),
                    "author": annot.info.get("author", "Unknown"),
                    "rect": [rect.x0, rect.y0, rect.x1, rect.y1],  # Позиция на странице
                    "modified": annot.info.get("modified", ""),
                    "subject": annot.info.get("subject", "")
                }
                comments.append(comment_data)
    
    doc.close()
    return comments

# Пути к файлам
comments_dir = r"D:\downloads\AI\md-mmd-pdf\comments"
output_file = r"D:\downloads\AI\md-mmd-pdf\comments\extracted.json"

# Извлекаем комментарии из всех PDF
all_comments = {}
for filename in os.listdir(comments_dir):
    if filename.endswith(".pdf"):
        pdf_path = os.path.join(comments_dir, filename)
        print(f"Обработка: {filename}")
        comments = extract_comments_from_pdf(pdf_path)
        all_comments[filename] = comments
        print(f"  Найдено комментариев: {len(comments)}")
        for i, c in enumerate(comments):
            print(f"    [{i+1}] Стр. {c['page']}, Тип: {c['type']}, Автор: {c['author']}")
            print(f"        Текст: {c['content'][:100]}")

# Сохраняем в JSON
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(all_comments, f, ensure_ascii=False, indent=2)

print(f"\nКомментарии сохранены в: {output_file}")
