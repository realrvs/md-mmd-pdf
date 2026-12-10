#!/usr/bin/env python3
"""
Создаёт новый DOCX с извлечёнными комментариями.

Использование:
    python scripts/create_docx_with_comments.py \
        --input test_chain_comments.docx \
        --output docx_with_comments.docx
"""

import argparse
import sys
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


def create_docx_with_comments(input_path: str, output_path: str) -> None:
    """Создаёт новый DOCX с комментариями из исходного файла."""
    # Открываем исходный документ
    src_doc = Document(input_path)
    
    # Создаём новый документ
    new_doc = Document()
    
    # Заголовок
    heading = new_doc.add_heading("DOCX с комментариями", level=0)
    heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
    
    # Копируем текст из исходного документа
    for para in src_doc.paragraphs:
        if para.text.strip():
            new_doc.add_paragraph(para.text)
    
    # Добавляем раздел с комментариями
    new_doc.add_paragraph("")  # Пустая строка
    new_doc.add_heading("Комментарии к документу", level=1)
    
    # Извлекаем комментарии
    comments = src_doc.comments
    print(f"Извлечено {len(comments)} комментариев")
    
    if not comments:
        print("Комментариев не найдено")
        new_doc.save(output_path)
        print(f"DOCX сохранён: {output_path}")
        return
    
    # Добавляем каждый комментарий как выделенный блок
    for i, comment in enumerate(comments, 1):
        # Номер и автор
        p_num = new_doc.add_paragraph()
        run_num = p_num.add_run(f"#{i} | {comment.author}")
        run_num.bold = True
        run_num.font.color.rgb = RGBColor(0, 100, 200)
        run_num.font.size = Pt(11)
        
        # Текст комментария
        p_text = new_doc.add_paragraph()
        run_text = p_text.add_run(comment.text)
        run_text.italic = True
        run_text.font.size = Pt(10)
        run_text.font.color.rgb = RGBColor(80, 80, 80)
        
        # Разделитель
        new_doc.add_paragraph("-" * 40)
    
    # Сохраняем
    new_doc.save(output_path)
    print(f"DOCX создан: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Создаёт DOCX с извлечёнными комментариями"
    )
    parser.add_argument(
        "--input", "-i",
        required=True,
        help="Входной DOCX с комментариями"
    )
    parser.add_argument(
        "--output", "-o",
        required=True,
        help="Выходной DOCX с комментариями"
    )
    
    args = parser.parse_args()
    create_docx_with_comments(args.input, args.output)


if __name__ == "__main__":
    main()
