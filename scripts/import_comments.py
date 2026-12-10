#!/usr/bin/env python3
"""
Обратный импорт комментариев из DOCX в Markdown.

Извлекает «живые» комментарии из word/comments.xml и дописывает
их в Markdown как блоки [!COMMENT], привязанные к ближайшему заголовку.

Использование:
    python scripts/import_comments.py --docx file.docx --md file.md [--dry-run]
"""

import argparse
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path
from typing import Optional


COMMENT_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
COMMENT_ATTR = '{' + COMMENT_NS + '}'


def extract_docx_comments(docx_path: str) -> list[dict]:
    """
    Извлекает комментарии из word/comments.xml в ZIP DOCX.

    Returns:
        Список dict с полями: id, author, date, text, anchor_paragraph_id
    """
    import zipfile

    comments_xml_path = 'word/comments.xml'

    try:
        with zipfile.ZipFile(docx_path, 'r') as zf:
            if comments_xml_path not in zf.namelist():
                raise ValueError(
                    f"No {comments_xml_path} found in {docx_path}"
                )
            xml_content = zf.read(comments_xml_path)
    except zipfile.BadZipFile:
        raise ValueError(f"Invalid DOCX file: {docx_path}")

    tree = ET.fromstring(xml_content)
    results = []

    for comment_elem in tree.findall(f'{COMMENT_ATTR}comment'):
        author = comment_elem.get(f'{COMMENT_ATTR}author', 'Unknown')
        initials = comment_elem.get(f'{COMMENT_ATTR}initials', '?')
        comment_id = comment_elem.get(f'{COMMENT_ATTR}id', '')

        # Дата — из атрибута или текущая
        date_attr = comment_elem.get(f'{COMMENT_ATTR}date', '')
        if date_attr:
            # Pandoc может записать ISO-8601
            comment_date = date_attr[:10]
        else:
            comment_date = date.today().isoformat()

        # Текст комментария — рекурсивно ищем все w:t элементы
        text_parts = []
        for t_elem in comment_elem.iter(f'{COMMENT_ATTR}t'):
            if t_elem.text:
                text_parts.append(t_elem.text)

        text = ''.join(text_parts).strip()

        # Anchor — ID параграфа, к которому привязан комментарий
        anchor = comment_elem.get(f'{COMMENT_ATTR}anchor', '') or comment_id

        results.append({
            'id': comment_id,
            'author': author.strip(),
            'date': comment_date,
            'text': text,
            'anchor': anchor,
        })

    return results


def dedup_hash(comment: dict) -> str:
    """
    Хеш для дедупликации: author + text (без даты, т.к. дата может отличаться).
    """
    raw = f"{comment['author']}|{comment['text']}"
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()[:16]


def find_anchor_line(md_lines: list[str], comment: dict) -> int:
    """
    Находит ближайший заголовок (anchor) для привязки комментария.
    Возвращает индекс строки заголовка.
    """
    # Ищем ближайший заголовок выше комментария
    # (в текущей реализации — последний заголовок в файле)
    last_header_idx = -1
    for i, line in enumerate(md_lines):
        if line.startswith('#'):
            last_header_idx = i
    return last_header_idx


def build_comment_block(comment: dict, comment_date: str) -> str:
    """
    Формирует блок [!COMMENT] для вставки в Markdown.
    """
    lines = [
        f"> [!COMMENT] {comment['author']}, {comment_date}",
        f"> {comment['text']}",
        f">",
        f"> Статус: открыт",
    ]
    return '\n'.join(lines)


def import_comments(
    docx_path: str,
    md_path: str,
    dry_run: bool = False,
    comment_date: Optional[str] = None,
) -> tuple[int, int, int]:
    """
    Импортирует комментарии из DOCX в Markdown.

    Returns:
        (added, skipped, errors)
    """
    if comment_date is None:
        comment_date = date.today().isoformat()

    docx = Path(docx_path)
    md = Path(md_path)

    if not docx.exists():
        print(f"Error: DOCX not found: {docx_path}", file=sys.stderr)
        sys.exit(1)
    if not md.exists():
        print(f"Error: Markdown not found: {md_path}", file=sys.stderr)
        sys.exit(1)

    # Извлекаем комментарии
    comments = extract_docx_comments(docx_path)
    print(f"Extracted {len(comments)} comment(s) from {docx_path}")

    # Читаем существующий Markdown
    content = md.read_text(encoding='utf-8')
    existing_lines = content.splitlines(keepends=True)

    # Собираем существующие хеши для дедупликации
    existing_hashes = set()
    for line_idx, line in enumerate(existing_lines):
        if '[!COMMENT]' in line:
            # Парсим автора и дату из строки
            # Формат: > [!COMMENT] Author, 2024-06-10
            match = re.match(r'^> \[!COMMENT\] (.+?), (\d{4}-\d{2}-\d{2})', line.strip())
            if match:
                author = match.group(1).strip()
                # Собираем текст комментария: первая строка текста (без статуса)
                text_lines = []
                for el in existing_lines[line_idx + 1:]:
                    if '[!COMMENT]' in el:
                        break  # новый комментарий — стоп
                    if el.startswith('> Статус:'):
                        break  # статус — не часть текста
                    if el.startswith('> '):
                        text_lines.append(el.strip()[2:])
                    elif el.strip() == '>':
                        continue
                    else:
                        break
                text = ' '.join(text_lines).strip()
                fake_comment = {'author': author, 'text': text}
                existing_hashes.add(dedup_hash(fake_comment))

    added = 0
    skipped = 0
    errors = 0
    new_blocks: list[str] = []

    for comment in comments:
        h = dedup_hash(comment)
        if h in existing_hashes:
            print(f"  SKIP (duplicate): {comment['author']}, {comment['date']}")
            skipped += 1
            continue

        block = build_comment_block(comment, comment_date)
        new_blocks.append(block)
        existing_hashes.add(h)
        added += 1
        print(f"  ADD: {comment['author']}, {comment['date']} — {comment['text'][:50]}...")

    if not new_blocks:
        print("No new comments to add.")
        return added, skipped, errors

    # Вставляем блоки после последнего заголовка
    md_lines = content.splitlines(keepends=True)
    insert_idx = len(md_lines)

    # Ищем последний заголовок
    for i, line in enumerate(md_lines):
        if line.startswith('#'):
            insert_idx = i + 1

    # Вставляем
    separator = '\n' if md_lines and md_lines[-1].strip() else ''
    insertion = separator + '\n'.join(new_blocks) + '\n\n'
    md_lines.insert(insert_idx, insertion)

    new_content = ''.join(md_lines)

    if dry_run:
        print(f"\n[dry-run] {added} comment(s) would be added, {skipped} skipped")
        print("[dry-run] New content (first 30 lines):")
        print('-' * 40)
        for line in new_content.splitlines()[:30]:
            print(line)
        print('-' * 40)
    else:
        md.write_text(new_content, encoding='utf-8')
        print(f"\nAdded:    {added} comment(s)")
        print(f"Skipped:  {skipped} duplicate(s)")
        print(f"Output:   {md}")

    return added, skipped, errors


def main():
    parser = argparse.ArgumentParser(
        description='Обратный импорт комментариев из DOCX в Markdown'
    )
    parser.add_argument(
        '--docx', required=True,
        help='Путь к DOCX с комментариями',
    )
    parser.add_argument(
        '--md', required=True,
        help='Путь к исходному Markdown',
    )
    parser.add_argument(
        '--dry-run', action='store_true',
        help='Показать результат без записи',
    )
    parser.add_argument(
        '--date', default=None,
        help='Дата для комментариев (ISO: YYYY-MM-DD)',
    )

    args = parser.parse_args()

    import_comments(
        docx_path=args.docx,
        md_path=args.md,
        dry_run=args.dry_run,
        comment_date=args.date,
    )


if __name__ == '__main__':
    main()
