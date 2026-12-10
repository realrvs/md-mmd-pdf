#!/usr/bin/env python3
"""
Создаёт Markdown-файл с комментариями из DOCX.

Показывает:
- Текст, к которому привязан комментарий
- Сами комментарии с авторами и ID
- Цепочки обсуждений

Использование:
    python scripts/export_comments_to_md.py \
        --input test_chain_comments.docx \
        --output comments_export.md
"""

import sys
import zipfile
import xml.etree.ElementTree as ET
import re
from pathlib import Path


def extract_comments_from_docx(docx_path: str) -> list:
    """Извлекает комментарии из DOCX с привязками к тексту."""
    with zipfile.ZipFile(docx_path, 'r') as zf:
        xml_content = zf.read('word/comments.xml')
        tree = ET.fromstring(xml_content)
    
    NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    comments = []
    
    for c in tree.findall('w:comment', NS):
        cid = c.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}id')
        author = c.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}author', 'Unknown')
        text = ''
        for t in c.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t'):
            if t.text:
                text += t.text
        
        comments.append({
            'id': cid,
            'author': author,
            'text': text.strip(),
        })
    
    return comments


def extract_paragraphs_with_comments(docx_path: str) -> list:
    """Извлекает параграфы с привязанными комментариями."""
    from docx import Document
    doc = Document(docx_path)
    
    result = []
    for i, p in enumerate(doc.paragraphs):
        xml = p._element.xml
        if 'commentReference' in xml:
            # Ищем w:id="..." внутри commentReference
            matches = re.findall(r'w:id="(\d+)"', xml)
            # Убираем дубликаты, сохраняя порядок
            seen = set()
            unique_ids = []
            for m in matches:
                if m not in seen:
                    seen.add(m)
                    unique_ids.append(m)
            
            if unique_ids:
                result.append({
                    'index': i,
                    'text': p.text.strip(),
                    'comment_ids': unique_ids,
                })
    
    return result


def build_comment_tree(paragraphs: list, comments: list) -> list:
    """Строит дерево комментариев по цепочкам."""
    # Создаём словарь комментариев
    comment_map = {c['id']: c for c in comments}
    
    # Группируем по параграфам
    chains = []
    for para in paragraphs:
        para_comments = []
        for cid in para['comment_ids']:
            if cid in comment_map:
                para_comments.append(comment_map[cid])
        
        chains.append({
            'paragraph_text': para['text'],
            'paragraph_index': para['index'],
            'comments': para_comments,
        })
    
    return chains


def generate_md(chains: list, output_path: str) -> None:
    """Генерирует Markdown-файл."""
    lines = []
    lines.append("# Комментарии к документу")
    lines.append("")
    lines.append(f"Всего комментариев: {sum(len(c['comments']) for c in chains)}")
    lines.append(f"Цепочек обсуждений: {len(chains)}")
    lines.append("")
    lines.append("---")
    lines.append("")
    
    chain_num = 0
    for chain in chains:
        if not chain['comments']:
            continue
        
        chain_num += 1
        
        # Заголовок цепочки
        lines.append(f"## Цепочка #{chain_num}")
        lines.append("")
        
        # Текст, к которому привязаны комментарии
        lines.append(f"**Привязано к параграфу {chain['paragraph_index']}**")
        lines.append("")
        lines.append(f"> {chain['paragraph_text']}")
        lines.append("")
        
        # Комментарии
        for i, comment in enumerate(chain['comments'], 1):
            lines.append(f"### #{comment['id']} | {comment['author']}")
            lines.append("")
            lines.append(f"> {comment['text']}")
            lines.append("")
        
        lines.append("---")
        lines.append("")
    
    # Сводка по авторам
    lines.append("## Сводка по авторам")
    lines.append("")
    author_counts = {}
    for chain in chains:
        for comment in chain['comments']:
            author = comment['author']
            author_counts[author] = author_counts.get(author, 0) + 1
    
    for author, count in sorted(author_counts.items(), key=lambda x: -x[1]):
        lines.append(f"- **{author}**: {count} комментарий(ев)")
    lines.append("")
    
    # Записываем
    output = Path(output_path)
    output.write_text('\n'.join(lines), encoding='utf-8')
    print(f"[OK] Markdown создан: {output_path}")
    print(f"  Цепочек: {chain_num}")
    print(f"  Всего комментариев: {sum(len(c['comments']) for c in chains)}")


def main():
    input_path = 'test_chain_comments.docx'
    output_path = 'comments_export.md'
    
    print("Извлечение комментариев из DOCX...")
    comments = extract_comments_from_docx(input_path)
    print(f"  Найдено {len(comments)} комментариев")
    
    print("\nИзвлечение параграфов с привязками...")
    paragraphs = extract_paragraphs_with_comments(input_path)
    print(f"  Найдено {len(paragraphs)} привязок")
    
    print("\nПостроение цепочек...")
    chains = build_comment_tree(paragraphs, comments)
    
    print("\nГенерация Markdown...")
    generate_md(chains, output_path)


if __name__ == '__main__':
    main()
