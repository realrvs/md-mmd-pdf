from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import re
import os

def parse_markdown(md_path):
    """Парсит markdown файл и извлекает текст + комментарии"""
    with open(md_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    document = Document()
    
    for line in lines:
        stripped = line.strip()
        
        # Заголовок
        if stripped.startswith('# '):
            p = document.add_heading(stripped[2:], level=1)
            continue
        
        # HTML-комментарий (комментарий к документу)
        comment_match = re.match(r'<!--\s*(.+?)\s*-->', stripped)
        if comment_match:
            comment_text = comment_match.group(1)
            # Формат: "Автор: текст" или просто "текст"
            if ': ' in comment_text:
                author, content = comment_text.split(': ', 1)
            else:
                author, content = "Автор", comment_text
            
            # Добавляем комментарий как выделенный абзац
            p = document.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            
            run = p.add_run(f"💬 {author}: {content}")
            run.font.size = Pt(10)
            run.font.color.rgb = RGBColor(0, 100, 200)
            run.font.italic = True
            continue
        
        # Изображение
        if stripped.startswith('!['):
            img_match = re.match(r'!\[([^\]]*)\]\(([^)]+)\)', stripped)
            if img_match:
                alt = img_match.group(1)
                src = img_match.group(2)
                # Путь к изображению относительно markdown файла
                md_dir = os.path.dirname(md_path)
                img_path = os.path.join(md_dir, src)
                if os.path.exists(img_path):
                    document.add_picture(img_path, width=Inches(4))
                continue
        
        # Пустая строка
        if not stripped:
            continue
        
        # Обычный текст
        document.add_paragraph(stripped)
    
    return document

# Пути
base_dir = r"D:\downloads\AI\md-mmd-pdf"
md_file = os.path.join(base_dir, "text_with_comments.md")
output_file = os.path.join(base_dir, "text_with_comments.docx")

print("Генерация DOCX...")
doc = parse_markdown(md_file)
doc.save(output_file)
print(f"Сохранено: {output_file}")
