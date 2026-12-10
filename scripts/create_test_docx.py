#!/usr/bin/env python3
"""
Создаёт тестовый DOCX с цепочкой комментариев.

Генерирует:
- Исходный документ с текстом
- Комментарии к различным частям документа
- Цепочку обсуждений (ответы на комментарии)

Использование:
    python scripts/create_test_docx.py
"""

from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


def create_test_docx(output_path: str) -> None:
    """Создаёт DOCX с цепочкой комментариев."""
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
    doc.add_paragraph("Основные технические параметры системы:")
    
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
    
    # Сохраняем
    doc.save(output_path)
    print(f"[OK] DOCX created: {output_path}")
    print(f"  Paragraphs: {len(doc.paragraphs)}")
    print(f"  Tables: {len(doc.tables)}")


def add_comments_to_docx(docx_path: str) -> None:
    """Добавляет цепочку комментариев к DOCX."""
    from docx import Document
    
    doc = Document(docx_path)
    
    # Цепочка 1: Обсуждение производительности
    # Комментарий 1: Предложение
    p = doc.paragraphs[1]  # Введение
    if p.runs:
        run1 = p.runs[0]
    else:
        run1 = p.add_run(p.text)
    comment1 = doc.add_comment(
        run1,
        "Предлагаю добавить метрику обработки ошибок в таблицу. "
        "Это критично для production-среды.",
        author="Иванов И.И."
    )
    
    # Цепочка 2: Обсуждение таблицы
    # Комментарий 2: Ответ на первый
    p_table = doc.paragraphs[4]  # Текст перед таблицей
    if p_table.runs:
        run2 = p_table.runs[0]
    else:
        run2 = p_table.add_run(p_table.text)
    comment2 = doc.add_comment(
        run2,
        "Согласен. Также нужно добавить колонку 'Приоритет' для каждого параметра.",
        author="Петрова А.С."
    )
    
    # Комментарий 3: Третий в цепочке
    p3 = doc.paragraphs[5]
    if p3.runs:
        run3 = p3.runs[0]
    else:
        run3 = p3.add_run(p3.text)
    comment3 = doc.add_comment(
        run3,
        "Отличная идея. Приоритеты: P0 - производительность, P1 - нагрузка, "
        "P2 - время отклика.",
        author="Сидоров К.В."
    )
    
    # Цепочка 4: Обсуждение функциональных требований
    p_bullets = doc.paragraphs[8]  # Первый буллет
    if p_bullets.runs:
        run4 = p_bullets.runs[0]
    else:
        run4 = p_bullets.add_run(p_bullets.text)
    comment4 = doc.add_comment(
        run4,
        "Добавьте поддержку формата PDF для полноты картины.",
        author="Козлова М.А."
    )
    
    # Цепочка 5: Отдельный комментарий к заключению
    p_conclusion = doc.paragraphs[-1]  # Заключение
    if p_conclusion.runs:
        run5 = p_conclusion.runs[0]
    else:
        run5 = p_conclusion.add_run(p_conclusion.text)
    comment5 = doc.add_comment(
        run5,
        "Рекомендую добавить раздел с планом внедрения и сроками.",
        author="Иванов И.И."
    )
    
    # Сохраняем с комментариями
    doc.save(docx_path)
    print(f"[OK] Added {5} comments to {docx_path}")


if __name__ == "__main__":
    output = "test_chain_comments.docx"
    create_test_docx(output)
    add_comments_to_docx(output)
    print("\nГотово! Файл:", output)
