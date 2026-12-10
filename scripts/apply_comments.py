#!/usr/bin/env python3
"""
Применяет комментарии из comments_export.md к DOCX,
создавая настоящие «живые» комментарии Word.

Использование:
    python scripts/apply_comments.py \
        --docx document.docx \
        --comments comments_export.md \
        --output document_final.docx
"""

import argparse
import re
import sys
from pathlib import Path


def parse_comments_md(md_path: str) -> list:
    """Парсит comments_export.md и возвращает список цепочек."""
    text = Path(md_path).read_text(encoding='utf-8')
    chains = []

    # Разбиваем по "## Цепочка #N"
    blocks = re.split(r'## Цепочка #\d+', text)[1:]
    for block in blocks:
        # Индекс параграфа
        para_match = re.search(
            r'\*\*Привязано к параграфу (\d+)\*\*', block
        )
        para_index = int(para_match.group(1)) - 1 if para_match else None

        # Текст-якорь
        anchor_match = re.search(r'\n>\s*(.+)', block)
        anchor = anchor_match.group(1).strip() if anchor_match else None

        # Комментарии
        comments = []
        # Ищем все блоки "### #N | Author\n\n> text"
        comment_blocks = re.split(r'### #\d+ \| ', block)
        for cb in comment_blocks[1:]:  # skip first empty split
            lines = cb.strip().split('\n')
            if lines:
                author = lines[0].strip()
                # Собираем текст комментария (строки, начинающиеся с ">")
                text_lines = []
                for line in lines[1:]:
                    line = line.strip()
                    if line.startswith('>'):
                        text_lines.append(line[1:].strip())
                    elif line.startswith('---'):
                        break
                    elif line:
                        text_lines.append(line)
                text = ' '.join(text_lines).strip()
                if text:
                    comments.append({
                        'id': '',
                        'author': author,
                        'text': text,
                    })

        if para_index is not None and comments:
            chains.append({
                'para_index': para_index,
                'anchor': anchor,
                'comments': comments,
            })

    return chains


def extract_initials(author: str) -> str:
    """Извлекает инициалы из ФИО."""
    parts = author.split()
    if len(parts) >= 2:
        # "Иванов И.И." -> "ИИ"
        initials = ''.join(
            p[0] for p in parts[1:] if p and p[0].isalpha()
        )[:2]
        return initials if initials else author[0]
    # Только имя или фамилия
    return author[0] if author else '?'


def apply_comments(docx_path: str, comments_md: str, output_path: str) -> None:
    """Применяет комментарии к DOCX."""
    from docx import Document

    doc = Document(docx_path)
    chains = parse_comments_md(comments_md)

    applied = 0
    skipped = 0

    for chain in chains:
        idx = chain['para_index']

        # Проверяем границы
        if idx < 0 or idx >= len(doc.paragraphs):
            print(f"[WARN] Параграф {idx} не найден (всего {len(doc.paragraphs)})")
            skipped += len(chain['comments'])
            continue

        para = doc.paragraphs[idx]

        # Привязываем ко всем runs параграфа
        runs = para.runs if para.runs else [para.add_run(para.text)]

        for comment in chain['comments']:
            try:
                initials = extract_initials(comment['author'])
                doc.add_comment(
                    runs=runs,
                    text=comment['text'],
                    author=comment['author'],
                    initials=initials,
                )
                applied += 1
            except Exception as e:
                print(f"[WARN] Ошибка при добавлении комментария "
                      f"к параграфу {idx}: {e}")
                skipped += 1

    doc.save(output_path)
    print(f"[OK] Применено: {applied} комментариев")
    if skipped:
        print(f"[WARN] Пропущено: {skipped} комментариев")
    print(f"[OK] Сохранено: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Применяет комментарии из Markdown к DOCX'
    )
    parser.add_argument(
        '--docx', '-d', required=True,
        help='Входной DOCX (без комментариев)',
    )
    parser.add_argument(
        '--comments', '-c', required=True,
        help='Файл comments_export.md с комментариями',
    )
    parser.add_argument(
        '--output', '-o', required=True,
        help='Выходной DOCX с комментариями',
    )

    args = parser.parse_args()

    if not Path(args.docx).exists():
        print(f"Error: DOCX not found: {args.docx}", file=sys.stderr)
        sys.exit(1)
    if not Path(args.comments).exists():
        print(f"Error: Comments not found: {args.comments}", file=sys.stderr)
        sys.exit(1)

    apply_comments(args.docx, args.comments, args.output)


if __name__ == '__main__':
    main()
