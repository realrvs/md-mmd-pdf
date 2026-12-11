#!/usr/bin/env python3
"""
Мёрж комментариев из DOCX в threads.yaml.

Использует w:id из word/comments.xml для детерминированной идентификации:
1. w:id → exact match (обновить entry)
2. anchor + author + timestamp → probable match (создать entry)
3. anchor + text (fuzzy) → fallback (с предупреждением)

Использование:
    python scripts/merge_comments.py \
        --docx review.docx \
        --yaml comments/threads.yaml \
        --dry-run
"""

import argparse
import hashlib
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import yaml


COMMENT_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
COMMENT_ATTR = '{' + COMMENT_NS + '}'


def extract_comments_from_docx(docx_path: str) -> list:
    """Извлекает комментарии из DOCX с source_id (w:id) и anchor."""
    import zipfile
    from docx import Document
    import re
    
    # Извлекаем comments.xml
    with zipfile.ZipFile(docx_path, 'r') as zf:
        xml_content = zf.read('word/comments.xml')
        tree = ET.fromstring(xml_content)
    
    comments = {}
    for c in tree.findall(f'{COMMENT_ATTR}comment'):
        cid = c.get(f'{COMMENT_ATTR}id')
        author = c.get(f'{COMMENT_ATTR}author', 'Unknown')
        text = ''
        for t in c.iter(f'{COMMENT_ATTR}t'):
            if t.text:
                text += t.text
        comments[cid] = {
            'source_id': cid,
            'author': author,
            'text': text.strip(),
            'timestamp': datetime.now(timezone.utc).isoformat(),
        }
    
    # Извлекаем anchor для каждого параграфа
    doc = Document(docx_path)
    paragraph_comments = {}  # index -> [source_ids]
    for i, p in enumerate(doc.paragraphs):
        xml = p._element.xml
        if 'commentReference' in xml:
            matches = re.findall(r'w:id="(\d+)"', xml)
            seen = set()
            for m in matches:
                if m not in seen:
                    seen.add(m)
                    paragraph_comments.setdefault(i, []).append(m)
    
    # Сопоставляем comments с anchors
    result = []
    for para_idx, source_ids in paragraph_comments.items():
        para_text = doc.paragraphs[para_idx].text.strip()
        for sid in source_ids:
            if sid in comments:
                comments[sid]['anchor'] = para_text
                comments[sid]['para_index'] = para_idx
                result.append(comments[sid])
    
    return result


def load_threads(yaml_path: str) -> dict:
    """Загружает threads.yaml."""
    with open(yaml_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def compute_anchor_hash(anchor: str) -> str:
    """Вычисляет хеш anchor-текста."""
    return f"sha256:{hashlib.sha256(anchor.encode('utf-8')).hexdigest()[:16]}"


def find_thread_by_anchor(threads: list, anchor: str) -> dict | None:
    """Находит thread по anchor-тексту."""
    for thread in threads:
        if thread['anchor'] == anchor:
            return thread
    return None


def find_entry_by_source_id(thread: dict, source_id: str) -> dict | None:
    """Находит entry по source_id внутри thread."""
    for entry in thread['entries']:
        if entry.get('source_id') == source_id:
            return entry
    return None


def merge_comments(
    docx_comments: list,
    threads_data: dict,
    dry_run: bool = False,
) -> dict:
    """
    Мёржит комментарии из DOCX в threads.yaml.
    
    Algorithm:
    1. w:id в source_ids thread → обновить entry
    2. w:id новый, anchor+author совпадают → добавить entry
    3. w:id новый, anchor новый → новый thread
    4. w:id пропал → orphaned
    """
    threads = threads_data.get('threads', [])
    actions = []
    
    # Создаём map: source_id → thread
    source_to_thread = {}
    for thread in threads:
        for entry in thread['entries']:
            sid = entry.get('source_id')
            if sid:
                source_to_thread[sid] = thread
    
    # Process new/updated comments from DOCX
    for comment in docx_comments:
        source_id = comment['source_id']
        anchor = comment['anchor']
        author = comment['author']
        text = comment['text']
        timestamp = comment['timestamp']
        
        # Step 1: existing entry in existing thread?
        existing_thread = source_to_thread.get(source_id)
        if existing_thread:
            entry = find_entry_by_source_id(existing_thread, source_id)
            if entry:
                # Update existing entry
                entry['text'] = text
                entry['timestamp'] = timestamp
                actions.append(f"UPDATE {source_id} in {existing_thread['id']}")
                continue
        
        # Step 2: find thread by anchor
        thread = find_thread_by_anchor(threads, anchor)
        
        if thread:
            # Step 2: check if thread already has this source_id
            if source_id not in thread['source_ids']:
                thread['source_ids'].append(source_id)
            
            # Check if entry already exists
            existing_entry = find_entry_by_source_id(thread, source_id)
            if existing_entry:
                existing_entry['text'] = text
                existing_entry['timestamp'] = timestamp
                actions.append(f"UPDATE {source_id} in {thread['id']}")
            else:
                # Add new entry
                new_id = f"C-{len(threads) * 100 + len(thread['entries']) + 1:03d}"
                parent_id = thread['entries'][-1]['id'] if thread['entries'] else None
                thread['entries'].append({
                    'id': new_id,
                    'source_id': source_id,
                    'author': author,
                    'timestamp': timestamp,
                    'text': text,
                    'parent_id': parent_id,
                })
                actions.append(f"ADD entry {new_id} to {thread['id']}")
        else:
            # Step 3: create new thread
            new_thread_id = f"TH-{len(threads) + 1:03d}"
            new_entry_id = f"C-{(len(threads) + 1) * 100 + 1:03d}"
            threads.append({
                'id': new_thread_id,
                'anchor': anchor,
                'anchor_hash': compute_anchor_hash(anchor),
                'status': 'open',
                'created': timestamp,
                'source_ids': [source_id],
                'entries': [{
                    'id': new_entry_id,
                    'source_id': source_id,
                    'author': author,
                    'timestamp': timestamp,
                    'text': text,
                    'parent_id': None,
                }],
            })
            actions.append(f"NEW thread {new_thread_id}")
    
    # Step 4: check for orphaned comments
    all_docx_ids = {c['source_id'] for c in docx_comments}
    for thread in threads:
        for entry in thread['entries']:
            sid = entry.get('source_id')
            if sid and sid not in all_docx_ids:
                if thread.get('status') != 'orphaned':
                    thread['status'] = 'orphaned'
                actions.append(f"ORPHAN {sid} in {thread['id']}")
    
    threads_data['threads'] = threads
    return threads_data, actions


def main():
    parser = argparse.ArgumentParser(
        description='Мёрж комментариев из DOCX в threads.yaml'
    )
    parser.add_argument(
        '--docx', '-d', required=True,
        help='DOCX с комментариями',
    )
    parser.add_argument(
        '--yaml', '-y', default='comments/threads.yaml',
        help='threads.yaml',
    )
    parser.add_argument(
        '--dry-run', action='store_true',
        help='Показать изменения без записи',
    )
    
    args = parser.parse_args()
    
    if not Path(args.docx).exists():
        print(f"Error: DOCX not found: {args.docx}", file=sys.stderr)
        sys.exit(1)
    if not Path(args.yaml).exists():
        print(f"Error: YAML not found: {args.yaml}", file=sys.stderr)
        sys.exit(1)
    
    print("Извлечение комментариев из DOCX...")
    docx_comments = extract_comments_from_docx(args.docx)
    print(f"  Найдено {len(docx_comments)} комментариев с anchors")
    
    print("\nЗагрузка threads.yaml...")
    threads_data = load_threads(args.yaml)
    print(f"  Загружено {len(threads_data.get('threads', []))} threads")
    
    print("\nМёрж...")
    threads_data, actions = merge_comments(docx_comments, threads_data)
    
    print(f"\nИзменения ({len(actions)}):")
    for action in actions:
        print(f"  - {action}")
    
    if args.dry_run:
        print("\n[dry-run] Changes would be applied:")
        yaml_str = yaml.dump(threads_data, allow_unicode=True, default_flow_style=False)
        print(yaml_str[:1000])
        print("...")
    else:
        output = Path(args.yaml)
        with open(output, 'w', encoding='utf-8') as f:
            yaml.dump(threads_data, f, allow_unicode=True, default_flow_style=False)
        print(f"\n[OK] {args.yaml} обновлён ({len(threads_data['threads'])} threads)")


if __name__ == '__main__':
    main()
