import pymupdf
import json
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

def extract_comments(pdf_path):
    """Извлекает комментарии с автором"""
    doc = pymupdf.open(pdf_path)
    comments = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        annots = page.annots()
        
        if annots:
            for annot in annots:
                xref = annot.xref
                raw = doc.xref_object(xref)
                
                # Парсим поля
                fields = {}
                for line in raw.strip().split('\n'):
                    line = line.strip()
                    if line.startswith('/'):
                        match = re.match(r'(/\S+)\s+(.+)', line)
                        if match:
                            fields[match.group(1)] = match.group(2).strip()
                
                # Декодируем поля
                content = decode_pdf_string(fields.get('/Contents', ''))
                author = decode_pdf_string(fields.get('/T', ''))
                subject = decode_pdf_string(fields.get('/Subj', ''))
                
                comment_data = {
                    "page": page_num + 1,
                    "content": content,
                    "author": author,
                    "subject": subject,
                    "type": annot.type[1],
                    "rect": [annot.rect.x0, annot.rect.y0, annot.rect.x1, annot.rect.y1]
                }
                comments.append(comment_data)
    
    doc.close()
    return comments

# Пути
base_dir = r"D:\downloads\AI\md-mmd-pdf"
comments_dir = os.path.join(base_dir, "comments")
md_file = os.path.join(base_dir, "text.md")

# 1. Извлекаем комментарии
print("Шаг 1: Извлечение комментариев с авторами...")
all_comments = []
for filename in sorted(os.listdir(comments_dir)):
    if filename.endswith(".pdf"):
        pdf_path = os.path.join(comments_dir, filename)
        comments = extract_comments(pdf_path)
        for c in comments:
            c["source"] = filename
            all_comments.append(c)
        print(f"  {filename}: {len(comments)} комментариев")

print(f"\nВсего комментариев: {len(all_comments)}")
for i, c in enumerate(all_comments):
    print(f"  [{i+1}] Автор: '{c['author']}' — '{c['content']}'")

# 2. Читаем markdown
print("\nШаг 2: Чтение markdown...")
with open(md_file, "r", encoding="utf-8") as f:
    lines = f.readlines()

# 3. Находим контентные строки
content_lines = []
for i, line in enumerate(lines):
    stripped = line.strip()
    if stripped and not stripped.startswith('#') and not stripped.startswith('!['):
        content_lines.append({"index": i, "text": stripped})

# 4. Привязываем комментарии
print("\nШаг 3: Привязка комментариев к строкам...")
for i, comment in enumerate(all_comments):
    line_index = i % len(content_lines)
    content_line = content_lines[line_index]
    comment["matched_line_index"] = content_line["index"]
    comment["matched_text"] = content_line["text"]
    print(f"  '{comment['content']}' (автор: '{comment['author']}') -> '{content_line['text']}'")

# 5. Объединяем
print("\nШаг 4: Объединение...")
text_to_comments = {}
for c in all_comments:
    text = c["matched_text"]
    if text not in text_to_comments:
        text_to_comments[text] = []
    text_to_comments[text].append(c)

unified = []
for text, comments in text_to_comments.items():
    unified.append({
        "text": text,
        "comments": [{"author": c["author"], "content": c["content"]} for c in comments]
    })

# 6. Генерируем markdown
print("\nШаг 5: Генерация markdown...")
output_lines = []
for i, line in enumerate(lines):
    stripped = line.strip()
    output_lines.append(line.rstrip())
    
    if stripped in text_to_comments:
        for c in text_to_comments[stripped]:
            output_lines.append(f"<!-- {c['author']}: {c['content']} -->")

output_md = os.path.join(base_dir, "text_with_comments.md")
with open(output_md, "w", encoding="utf-8") as f:
    f.write('\n'.join(output_lines))

print(f"  Сохранено: {output_md}")

# 7. Сохраняем JSON
unified_file = os.path.join(comments_dir, "unified.json")
with open(unified_file, "w", encoding="utf-8") as f:
    json.dump(unified, f, ensure_ascii=False, indent=2)

print(f"  Сохранено: {unified_file}")
print("\nГотово!")
