import pymupdf
import os
import re

def decode_pdf_string(s):
    """Декодирует PDF строку из шестнадцатеричной или unicode формы"""
    # Шестнадцатеричная форма: <FEFF0420043E...>
    if s.startswith('<') and s.endswith('>'):
        hex_str = s[1:-1]
        if hex_str.upper().startswith('FEFF'):
            # UTF-16BE с BOM
            hex_str = hex_str[4:]  # убираем BOM
            return bytes.fromhex(hex_str).decode('utf-16-be')
        else:
            # Обычная шестнадцатеричная
            return bytes.fromhex(hex_str).decode('utf-8', errors='replace')
    return s

def extract_all(pdf_path):
    doc = pymupdf.open(pdf_path)
    print(f"\n=== {os.path.basename(pdf_path)} ===")
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        annots = page.annots()
        
        if annots:
            for annot in annots:
                xref = annot.xref
                raw = doc.xref_object(xref)
                
                print(f"\nАннотация на стр. {page_num + 1}:")
                
                # Извлекаем все поля из сырого PDF объекта
                fields = {}
                for line in raw.strip().split('\n'):
                    line = line.strip()
                    if line.startswith('/'):
                        # Парсим ключ: значение
                        match = re.match(r'(/\S+)\s+(.+)', line)
                        if match:
                            key = match.group(1)
                            value = match.group(2).strip()
                            fields[key] = value
                
                # Декодируем закодированные поля
                for key in ['/T', '/Contents', '/Subj', '/RC']:
                    if key in fields:
                        decoded = decode_pdf_string(fields[key])
                        print(f"  {key}: '{decoded}'")
                
                # Показываем все поля
                print(f"\n  Все поля:")
                for key, value in fields.items():
                    if key not in ['/T', '/Contents', '/Subj', '/RC']:
                        print(f"    {key}: {value}")
    
    doc.close()

comments_dir = r"D:\downloads\AI\md-mmd-pdf\comments"

for filename in sorted(os.listdir(comments_dir)):
    if filename.endswith(".pdf"):
        extract_all(os.path.join(comments_dir, filename))
