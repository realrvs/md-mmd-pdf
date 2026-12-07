from docx import Document
import pymupdf
import os
import re

def decode_pdf_string(s):
    """Декодирует PDF строку из UTF-16BE"""
    if s.startswith('<') and s.endswith('>'):
        hex_str = s[1:-1]
        if hex_str.upper().startswith('FEFF'):
            hex_str = hex_str[4:]
            return bytes.fromhex(hex_str).decode('utf-16-be')
        else:
            return bytes.fromhex(hex_str).decode('utf-8', errors='replace')
    return s

def extract_pdf_annotations(pdf_path):
    """Извлекает аннотации из PDF"""
    doc = pymupdf.open(pdf_path)
    comments = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        annots = page.annots()
        
        if annots:
            for annot in annots:
                xref = annot.xref
                raw = doc.xref_object(xref)
                
                fields = {}
                for line in raw.strip().split('\n'):
                    line = line.strip()
                    if line.startswith('/'):
                        match = re.match(r'(/\S+)\s+(.+)', line)
                        if match:
                            fields[match.group(1)] = match.group(2).strip()
                
                content = decode_pdf_string(fields.get('/Contents', ''))
                author = decode_pdf_string(fields.get('/T', ''))
                
                comment_data = {
                    "page": page_num + 1,
                    "content": content,
                    "author": author if author else None,
                    "type": annot.type[1],
                    "rect": [annot.rect.x0, annot.rect.y0, annot.rect.x1, annot.rect.y1]
                }
                comments.append(comment_data)
    
    doc.close()
    return comments

def extract_docx_comments(docx_path):
    """Извлекает комментарии из DOCX файла"""
    doc = Document(docx_path)
    comments = []
    
    if hasattr(doc, 'comments') and doc.comments:
        for comment in doc.comments:
            comment_data = {
                "text": comment.text,
                "author": comment.author,
                "initials": comment.initials,
                "paragraphs": [p.text for p in comment.paragraphs]
            }
            comments.append(comment_data)
    
    return comments

# Пути
comments_dir = r"D:\downloads\AI\md-mmd-pdf\comments"
base_dir = r"D:\downloads\AI\md-mmd-pdf"

# 1. Извлекаем комментарии из всех файлов
print("=== Извлечение комментариев ===\n")

all_comments = []

for filename in sorted(os.listdir(comments_dir)):
    filepath = os.path.join(comments_dir, filename)
    
    if filename.endswith('.pdf'):
        print(f"PDF: {filename}")
        comments = extract_pdf_annotations(filepath)
        for c in comments:
            c["source"] = filename
            c["format"] = "pdf"
            all_comments.append(c)
        print(f"  Найдено: {len(comments)} аннотаций")
        
    elif filename.endswith('.docx'):
        print(f"DOCX: {filename}")
        comments = extract_docx_comments(filepath)
        for c in comments:
            c["source"] = filename
            c["format"] = "docx"
            all_comments.append(c)
        print(f"  Найдено: {len(comments)} комментариев")

print(f"\nВсего комментариев: {len(all_comments)}")
for i, c in enumerate(all_comments):
    print(f"  [{i+1}] {c.get('author', 'N/A')} — {c.get('content', c.get('text', ''))} (из {c['source']})")

# 2. Читаем markdown для привязки
print("\n=== Привязка к тексту ===\n")

md_file = os.path.join(base_dir, "text.md")
with open(md_file, "r", encoding="utf-8") as f:
    md_lines = f.readlines()

# Находим контентные строки (исключая заголовки, пустые, изображения)
content_lines = []
for i, line in enumerate(md_lines):
    stripped = line.strip()
    if stripped and not stripped.startswith('#') and not stripped.startswith('!['):
        content_lines.append({"index": i, "text": stripped})

print(f"Контентных строк: {len(content_lines)}")
for i, cl in enumerate(content_lines):
    print(f"  [{i}] '{cl['text']}'")

# 3. Привязываем комментарии к строкам
print("\n=== Привязка ===\n")

if len(content_lines) > 0:
    for i, comment in enumerate(all_comments):
        line_index = i % len(content_lines)
        content_line = content_lines[line_index]
        comment["matched_line_index"] = content_line["index"]
        comment["matched_text"] = content_line["text"]
        
        print(f"  '{comment.get('content', comment.get('text', ''))}' "
              f"(автор: '{comment.get('author', 'N/A')}') -> "
              f"строка {content_line['index']}: '{content_line['text']}'")

# 4. Сохраняем результат
print("\n=== Результат ===\n")

result_file = os.path.join(base_dir, "comments", "all_comments.json")
import json

with open(result_file, "w", encoding="utf-8") as f:
    json.dump(all_comments, f, ensure_ascii=False, indent=2)

print(f"Сохранено в: {result_file}")
