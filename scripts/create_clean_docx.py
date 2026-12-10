#!/usr/bin/env python3
"""
Создаёт чистый DOCX без комментариев для применения apply_comments.py.

Использование:
    python scripts/create_clean_docx.py
"""

from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH


def create_clean_docx(output_path: str) -> None:
    """Создаёт DOCX с текстом из comments_export.md (без комментариев)."""
    doc = Document()
    
    # Заголовок
    heading = doc.add_heading("Тестовый документ для проверки комментариев", level=0)
    heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
    
    # Введение
    doc.add_heading("1. Введение", level=1)
    doc.add_paragraph(
        "Этот документ предназначен для тестирования системы извлечения и "
        "обработки комментариев. В нём содержатся различные типы контента "
        "и цепочки обсуждений."
    )
    
    # Раздел с таблицей
    doc.add_heading("2. Технические требования", level=1)
    doc.add_paragraph(
        "Основные технические параметры системы:"
    )
    
    table = doc.add_table(rows=4, cols=3, style="Table Grid")
    table.cell(0, 0).text = "Параметр"
    table.cell(0, 1).text = "Значение"
    table.cell(0, 2).text = "Единица"
    
    rows = [
        ("Производительность", "1000", "опер/с"),
        ("Нагрузка", "80", "%"),
        ("Время отклика", "200", "мс"),
    ]
    for i, (param, value, unit) in enumerate(rows, 1):
        table.cell(i, 0).text = param
        table.cell(i, 1).text = value
        table.cell(i, 2).text = unit
    
    # Раздел с буллетами
    doc.add_heading("3. Функциональные требования", level=1)
    doc.add_paragraph("Система должна поддерживать:")
    
    bullets = [
        "Обработку документов в формате DOCX",
        "Извлечение комментариев из аннотаций",
        "Привязку комментариев к тексту",
        "Генерацию отчётов в Markdown",
    ]
    for bullet in bullets:
        doc.add_paragraph(bullet, style="List Bullet")
    
    # Заключение
    doc.add_heading("4. Заключение", level=1)
    doc.add_paragraph(
        "Документ подведён итоги и рекомендации по дальнейшему развитию системы."
    )
    
    doc.save(output_path)
    print(f"[OK] Чистый DOCX создан: {output_path}")
    print(f"  Параграфов: {len(doc.paragraphs)}")


if __name__ == '__main__':
    create_clean_docx('document_clean.docx')
