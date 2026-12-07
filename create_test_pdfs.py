import pymupdf
import os

def create_pdf_with_comment(pdf_path, comment_text, author_name):
    """Создаёт PDF с аннотацией-комментарием"""
    doc = pymupdf.open()
    page = doc.new_page()
    
    # Добавляем текст
    page.insert_text((50, 100), "Тестовый документ", fontname="helv", fontsize=16)
    page.insert_text((50, 140), "Это строка для комментария", fontname="helv", fontsize=12)
    page.insert_text((50, 180), "Ещё один текст", fontname="helv", fontsize=12)
    
    # Создаём аннотацию-комментарий
    rect = pymupdf.Rect(50, 125, 250, 145)
    annot = page.add_highlight_annot(rect)
    
    # Устанавливаем текст комментария и автора
    annot.set_info(
        title=author_name,
        content=comment_text
    )
    annot.update()
    
    doc.save(pdf_path)
    doc.close()
    print(f"Создан: {pdf_path} с комментарием '{comment_text}' от '{author_name}'")

# Создаём тестовые файлы
output_dir = r"D:\downloads\AI\md-mmd-pdf\test-comments"
os.makedirs(output_dir, exist_ok=True)

create_pdf_with_comment(
    os.path.join(output_dir, "test1.pdf"),
    "Нужно добавить введение",
    "Анна Иванова"
)

create_pdf_with_comment(
    os.path.join(output_dir, "test2.pdf"),
    "Заменить на более современный вариант",
    "Пётр Сидоров"
)

create_pdf_with_comment(
    os.path.join(output_dir, "test3.pdf"),
    "Проверить данные на странице 2",
    "Мария Петрова"
)

print("\nВсе PDF файлы созданы!")
