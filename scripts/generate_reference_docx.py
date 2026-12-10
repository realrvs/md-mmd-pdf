#!/usr/bin/env python3
"""
Генерация reference.docx со стилем «Цитата» как блок комментария.

Стиль «Цитата» настраивается с визуальными маркерами комментария:
- рамка (border)
- иконка 💬 (в префиксе)
- фон (shading)

Использование:
    python scripts/generate_reference_docx.py [output_path]
"""

import sys
from pathlib import Path

from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn


COMMENT_ICON = "\U0001F4AC"  # 💬


def add_custom_style(doc: Document) -> None:
    """
    Создаёт/обновляет стиль «Цитата» с визуальными маркерами комментария.
    """
    style_name = "Цитата"
    styles = doc.styles

    # Проверяем, существует ли стиль
    if style_name in styles:
        style = styles[style_name]
    else:
        from docx.enum.style import WD_STYLE_TYPE
        style = styles.add_style(style_name, WD_STYLE_TYPE.PARAGRAPH)

    # Базовые настройки шрифта
    font = style.font
    font.name = "Arial"
    font.size = Pt(11)
    font.italic = True
    font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    # Отступы
    pf = style.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(6)
    pf.left_indent = Cm(1.5)

    # Рамка (border)
    from docx.oxml import OxmlElement
    pPr = style.element.get_or_add_pPr()
    bdr = OxmlElement('w:pBdr')
    for edge, size in [
        ('bottom', 4),
        ('left', 4),
        ('right', 4),
        ('top', 4),
    ]:
        box = OxmlElement(f'w:{edge}')
        box.set(qn('w:val'), 'single')
        box.set(qn('w:sz'), str(size))
        box.set(qn('w:space'), '4')
        box.set(qn('w:color'), 'D0E0F0')
        bdr.append(box)
    pPr.append(bdr)

    # Фон (shading)
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), 'F0F6FC')
    shd.set(qn('w:val'), 'clear')
    pPr.append(shd)


def generate_reference_docx(output_path: str) -> None:
    """
    Создаёт reference.docx с настроенным стилем «Цитата» и примером.
    """
    doc = Document()

    # Заголовок
    heading = doc.add_heading('Шаблон reference.docx', level=1)
    heading.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # Обычный параграф
    doc.add_paragraph(
        'Это пример основного текста документа. '
        'Стиль «Цитата» используется для отображения комментариев заказчика.'
    )

    # Пример комментария в стиле «Цитата»
    quote = doc.add_paragraph(style="Цитата")
    run_icon = quote.add_run(f"{COMMENT_ICON} ")
    run_icon.font.size = Pt(11)
    run_comment = quote.add_run(
        "Иванов И.И., 2024-06-10\n"
        "Предлагаю изменить формулировку в этом абзаце на более точную."
    )
    run_comment.italic = True

    # Ещё один параграф
    doc.add_paragraph(
        'Продолжение основного текста после комментария.'
    )

    # Сохраняем
    out = Path(output_path)
    doc.save(str(out))
    print(f"Generated: {out}")


def main():
    output = sys.argv[1] if len(sys.argv) > 1 else "reference.docx"
    generate_reference_docx(output)


if __name__ == '__main__':
    main()
