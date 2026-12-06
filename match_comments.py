import json
import pymupdf
import re

def get_pdf_text_with_positions(pdf_path):
    """Извлекает текст из PDF с позициями строк"""
    doc = pymupdf.open(pdf_path)
    text_blocks = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        blocks = page.get_text("blocks")
        
        for block in blocks:
            x0, y0, x1, y1, text, block_no, block_type = block
            text_blocks.append({
                "page": page_num + 1,
                "text": text.strip(),
                "y": y0,  # Вертикальная позиция строки
                "x": x0,
                "rect": [x0, y0, x1, y1]
            })
    
    doc.close()
    return text_blocks

def match_comments_to_text(comments, text_blocks):
    """Привязывает комментарии к строкам текста по вертикальной координате"""
    matches = []
    
    for comment in comments:
        comment_y = comment["rect"][1]  # Y координата комментария
        
        # Ищем ближайшую строку текста
        best_match = None
        best_distance = float('inf')
        
        for block in text_blocks:
            block_y = block["y"]
            distance = abs(block_y - comment_y)
            
            if distance < best_distance and distance < 50:  # Допуск 50 пунктов
                best_distance = distance
                best_match = block
        
        if best_match:
            matches.append({
                "comment": comment,
                "matched_text": best_match["text"],
                "page": best_match["page"],
                "distance": best_distance
            })
    
    return matches

# Загружаем извлечённые комментарии
with open(r"D:\downloads\AI\md-mmd-pdf\comments\extracted.json", "r", encoding="utf-8") as f:
    all_comments = json.load(f)

# Извлекаем текст из PDF с позициями
pdf_path = r"D:\downloads\AI\md-mmd-pdf\text.pdf"
text_blocks = get_pdf_text_with_positions(pdf_path)

print("Текст из PDF:")
for i, block in enumerate(text_blocks[:20]):
    print(f"  [{i}] Стр. {block['page']}, Y={block['y']:.1f}: {block['text'][:60]}")

print("\nКомментарии:")
for filename, comments in all_comments.items():
    for c in comments:
        print(f"  {filename}: '{c['content']}' (стр. {c['page']}, Y={c['rect'][1]:.1f})")

# Привязываем комментарии к тексту
print("\n--- Привязка комментариев к тексту ---")
all_matches = []

for filename, comments in all_comments.items():
    matches = match_comments_to_text(comments, text_blocks)
    all_matches.extend(matches)
    
    for m in matches:
        print(f"\n  Комментарий: '{m['comment']['content']}'")
        print(f"  Привязан к: '{m['matched_text']}'")
        print(f"  Страница: {m['page']}, Расстояние: {m['distance']:.1f}")

# Объединяем комментарии
print("\n--- Объединённые комментарии ---")
unified_comments = []
for m in all_matches:
    unified_comments.append({
        "text": m["matched_text"],
        "page": m["page"],
        "comment": m["comment"]["content"],
        "type": m["comment"]["type"],
        "subject": m["comment"].get("subject", "")
    })

# Выводим результат
print("\nИтоговый результат:")
for i, uc in enumerate(unified_comments, 1):
    print(f"\n{i}. Текст: '{uc['text']}'")
    print(f"   Страница: {uc['page']}")
    print(f"   Комментарий: '{uc['comment']}'")

# Сохраняем результат
output_file = r"D:\downloads\AI\md-mmd-pdf\comments\unified.json"
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(unified_comments, f, ensure_ascii=False, indent=2)

print(f"\nРезультат сохранён в: {output_file}")
