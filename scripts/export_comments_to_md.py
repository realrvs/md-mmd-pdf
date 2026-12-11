#!/usr/bin/env python3
"""
Экспорт комментариев из DOCX в Markdown и YAML.

Показывает:
- Текст, к которому привязан комментарий
- Сами комментарии с авторами и ID
- Цепочки обсуждений

Использование:
    python scripts/export_comments_to_md.py \
        --input test_chain_comments.docx \
        --md comments_export.md \
        --yaml comments/threads.yaml
"""

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path


COMMENT_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
COMMENT_ATTR = '{' + COMMENT_NS + '}'


def extract_comments_from_docx(docx_path: str) -> list:
    """Извлекает комментарии из DOCX с source_id (w:id)."""
    import zipfile
    
    with zipfile.ZipFile(docx_path, 'r') as zf:
        xml_content = zf.read('word/comments.xml')
        tree = ET.fromstring(xml_content)
    
    comments = []
    
    for c in tree.findall(f'{COMMENT_ATTR}comment'):
        cid = c.get(f'{COMMENT_ATTR}id')
        author = c.get(f'{COMMENT_ATTR}author', 'Unknown')
        text = ''
        for t in c.iter(f'{COMMENT_ATTR}t'):
            if t.text:
                text += t.text
        
        comments.append({
            'source_id': cid,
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
            matches = re.findall(r'w:id="(\d+)"', xml)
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
    comment_map = {c['source_id']: c for c in comments}
    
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
        
        lines.append(f"## Цепочка #{chain_num}")
        lines.append("")
        lines.append(f"**Привязано к параграфу {chain['paragraph_index']}**")
        lines.append("")
        lines.append(f"> {chain['paragraph_text']}")
        lines.append("")
        
        for comment in chain['comments']:
            lines.append(f"### #{comment['source_id']} | {comment['author']}")
            lines.append("")
            lines.append(f"> {comment['text']}")
            lines.append("")
        
        lines.append("---")
        lines.append("")
    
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
    
    output = Path(output_path)
    output.write_text('\n'.join(lines), encoding='utf-8')
    print(f"[OK] Markdown создан: {output_path}")
    print(f"  Цепочек: {chain_num}")
    print(f"  Всего комментариев: {sum(len(c['comments']) for c in chains)}")


def generate_yaml(chains: list, output_path: str) -> None:
    """Генерирует YAML-файл с threads.yaml структурой."""
    import yaml
    
    threads = []
    thread_num = 0
    
    for chain in chains:
        if not chain['comments']:
            continue
        
        thread_num += 1
        thread_id = f"TH-{thread_num:03d}"
        
        # Собираем source_ids для thread
        source_ids = [c['source_id'] for c in chain['comments'] if c['source_id']]
        
        # Вычисляем anchor_hash
        anchor = chain['paragraph_text'][:100]
        anchor_hash = f"sha256:{hash(anchor.encode('utf-8')) & 0xFFFFFFFF:08x}"
        
        # Создаём entries
        entries = []
        for i, comment in enumerate(chain['comments']):
            entry_id = f"C-{thread_num * 100 + i + 1:03d}"
            parent_id = None
            if i > 0:
                parent_id = entries[-1]['id']
            
            entries.append({
                'id': entry_id,
                'source_id': comment['source_id'],
                'author': comment['author'],
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'text': comment['text'],
                'parent_id': parent_id,
            })
        
        threads.append({
            'id': thread_id,
            'anchor': anchor,
            'anchor_hash': anchor_hash,
            'status': 'open',
            'created': datetime.now(timezone.utc).isoformat(),
            'source_ids': source_ids,
            'entries': entries,
        })
    
    yaml_data = {'threads': threads}
    
    output = Path(output_path)
    with open(output, 'w', encoding='utf-8') as f:
        yaml.dump(yaml_data, f, allow_unicode=True, default_flow_style=False)
    
    print(f"[OK] YAML создан: {output_path}")
    print(f"  Threads: {len(threads)}")


def main():
    parser = argparse.ArgumentParser(
        description='Экспорт комментариев из DOCX в Markdown и YAML'
    )
    parser.add_argument(
        '--input', '-i', required=True,
        help='Входной DOCX с комментариями',
    )
    parser.add_argument(
        '--md', '-m', default='comments_export.md',
        help='Выходной Markdown (по умолчанию: comments_export.md)',
    )
    parser.add_argument(
        '--yaml', '-y', default='comments/threads.yaml',
        help='Выходной YAML (по умолчанию: comments/threads.yaml)',
    )
    
    args = parser.parse_args()
    
    if not Path(args.input).exists():
        print(f"Error: DOCX not found: {args.input}", file=sys.stderr)
        sys.exit(1)
    
    print("Извлечение комментариев из DOCX...")
    comments = extract_comments_from_docx(args.input)
    print(f"  Найдено {len(comments)} комментариев")
    
    print("\nИзвлечение параграфов с привязками...")
    paragraphs = extract_paragraphs_with_comments(args.input)
    print(f"  Найдено {len(paragraphs)} привязок")
    
    print("\nПостроение цепочек...")
    chains = build_comment_tree(paragraphs, comments)
    
    if args.md:
        print("\nГенерация Markdown...")
        generate_md(chains, args.md)
    
    if args.yaml:
        print("\nГенерация YAML...")
        generate_yaml(chains, args.yaml)


if __name__ == '__main__':
    main()
