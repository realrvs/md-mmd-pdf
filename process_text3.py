from docx import Document
import os

docx_path = r"D:\downloads\AI\md-mmd-pdf\comments\text3.docx"

doc = Document(docx_path)
comments = list(doc.comments)

original = comments[0]
reply = comments[1]

# Заменяем переносы строк на \n для markdown
original_text = original.text.replace('\n', ' ')
reply_text = reply.text.replace('\n', ' ')

# Формируем markdown-таблицу
table = f"""| Комментарий | Ответ |
|-------------|-------|
| {original_text} | {reply_text} |"""

print(table)

# Сохраняем
output_path = r"D:\downloads\AI\md-mmd-pdf\comments\text3_table.md"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(table)

print(f"\n\nСохранено в: {output_path}")
