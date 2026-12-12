"""Генерация reference.docx для Pandoc.

Создаёт DOCX-шаблон с кастомным стилем цитаты, который отображает
блоки [!COMMENT] как стилизованные блоки комментариев (с фоном,
рамкой и акцентным цветом) при сборке review-DOCX.

Использует python-docx, без внешних зависимостей.
"""

import sys
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm


# ---------------------------------------------------------------------------
# Константы
# ---------------------------------------------------------------------------

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "openspec" / "changes" / "conversations" / "docs"
OUTPUT_FILE = OUTPUT_DIR / "reference.docx"

# Цвета для блока комментария (светло-жёлтый / голубой акцент)
COMMENT_BG = "D9EAD3"       # светло-зелёный фон (theme-friendly)
COMMENT_BORDER = "548235"   # тёмно-зелёная рамка
COMMENT_TEXT = "375623"     # тёмно-зелёный текст
COMMENT_LABEL = "BF8F00"    # янтарный для метки [!COMMENT]


# ---------------------------------------------------------------------------
# Вспомогательные функции
# ---------------------------------------------------------------------------

def set_cell_shading(cell, color: str):
    """Установить заливку ячейки таблицы (используется для Quote-стиля)."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shading = tcPr.find(qn("w:shd"))
    if shading is None:
        shading = etree.SubElement(tcPr, qn("w:shd"))
    shading.set(qn("w:fill"), color)
    shading.set(qn("w:val"), "clear")


def add_styled_comment_block(doc: Document):
    """Добавить в документ пример блока комментария — это определяет
    визуальный стиль, который Pandoc применит к blockquote-элементам."""
    # Создаём таблицу 1x1 как контейнер для стилизованного блока
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    cell = table.cell(0, 0)

    # Добавляем параграф с меткой [!COMMENT]
    label_para = cell.paragraphs[0]
    label_para.alignment = WD_ALIGN_PARAGRAPH.LEFT

    run = label_para.add_run("[!COMMENT] Иванов И.И., 2024-06-10")
    run.bold = True
    run.font.color.rgb = RGBColor.from_string(COMMENT_LABEL)
    run.font.size = Pt(10)
    run.font.name = "Calibri"

    # Параграф с текстом комментария
    text_para = cell.add_paragraph()
    text_run = text_para.add_run(
        "Предлагаю изменить формулировку в этом абзаце на более точную."
    )
    text_run.font.size = Pt(10)
    text_run.font.name = "Calibri"
    text_run.font.color.rgb = RGBColor.from_string(COMMENT_TEXT)

    # Параграф со статусом
    status_para = cell.add_paragraph()
    status_run = status_para.add_run("Статус: открыт")
    status_run.font.size = Pt(9)
    status_run.font.name = "Calibri"
    status_run.font.italic = True
    status_run.font.color.rgb = RGBColor.from_string(COMMENT_TEXT)

    # Добавляем задержку — пустой параграф для визуального разделителя
    cell.add_paragraph()

    # Добавляем пример обычной цитаты (без [!COMMENT]) — должна остаться
    # без特殊ной стилизации, просто blockquote
    doc.add_paragraph(
        "Это обычная цитата — без маркера [!COMMENT], "
        "должна отображаться стандартным стилем."
    )


def apply_paragraph_shading(paragraph, color: str):
    """Применяет заливку к параграфу через XML-нотацию."""
    pPr = paragraph._p.get_or_add_pPr()
    shading = pPr.makeelement(qn("w:shd"), {
        qn("w:fill"): color,
        qn("w:val"): "clear",
        qn("w:type"): "clear",
        qn("w:pos"): "topLeft",
    })
    pPr.append(shading)


def main():
    # pylint: disable=import-outside-toplevel
    from lxml import etree

    doc = Document()

    # Настраиваем базовые стили документа
    style = doc.styles["Normal"]
    font = style.font
    font.name = "Calibri"
    font.size = Pt(11)

    # Настраиваем стиль "Quote" — именно его использует Pandoc для blockquote
    quote_style = doc.styles["Quote"]
    qf = quote_style.font
    qf.name = "Calibri"
    qf.size = Pt(10)
    qf.italic = False
    qf.color.rgb = RGBColor.from_string(COMMENT_TEXT)

    # Добавляем отступы и рамку для стиля Quote
    qp = quote_style.paragraph_format
    qp.space_before = Pt(6)
    qp.space_after = Pt(6)
    qp.left_indent = Cm(1.5)

    # Рамка вокруг цитаты
    from docx.oxml.ns import qn as _qn
    from lxml import etree

    pPr = quote_style.element.get_or_add_pPr()

    # Рамка
    borders = pPr.makeelement(_qn("w:pBdr"), {})
    bottom = borders.makeelement(_qn("w:bottom"), {
        _qn("w:val"): "single",
        _qn("w:sz"): "6",
        _qn("w:space"): "1",
        _qn("w:color"): COMMENT_BORDER,
    })
    borders.append(bottom)
    pPr.append(borders)

    # Заливка фона
    shading = pPr.makeelement(_qn("w:shd"), {
        _qn("w:fill"): COMMENT_BG,
        _qn("w:val"): "clear",
        _qn("w:type"): "clear",
        _qn("w:pos"): "topLeft",
    })
    pPr.append(shading)

    # Добавляем пример блока комментария в тело документа
    add_styled_comment_block(doc)

    # Сохраняем
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT_FILE))
    print(f"reference.docx создан: {OUTPUT_FILE}")
    print(f"Размер: {OUTPUT_FILE.stat().st_size} байт")


if __name__ == "__main__":
    main()
