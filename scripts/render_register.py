#!/usr/bin/env python3
"""
Генерация comments_register.md из comments/threads.yaml.

Читает структурированный журнал комментариев и генерирует
Markdown-файл с таблицей threads, entries и статусами.

Использование:
    python scripts/render_register.py [--yaml <file>] [--output <file>]
"""

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml


STATUS_LABELS = {
    'open': 'Открыт',
    'resolved': 'Решён',
    'wontfix': 'Не исправим',
    'orphaned': 'Orphaned',
}


def load_threads(yaml_path: str) -> dict:
    """Загружает threads.yaml."""
    path = Path(yaml_path)
    if not path.exists():
        print(f"Error: YAML not found: {yaml_path}", file=sys.stderr)
        sys.exit(1)
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def render_status(status: str) -> str:
    """Возвращает человеко-читаемый статус."""
    return STATUS_LABELS.get(status, status)


def format_timestamp(ts: str) -> str:
    """Форматирует ISO-timestamp в читаемый вид."""
    try:
        dt = datetime.fromisoformat(ts)
        return dt.strftime('%Y-%m-%d %H:%M')
    except (ValueError, TypeError):
        return ts or '—'


def render_thread(thread: dict, index: int) -> str:
    """Рендерит один thread в Markdown."""
    lines = []
    lines.append(f"## Цепочка #{index} — [{thread['id']}]")
    lines.append("")
    lines.append(f"**Привязка:** {thread.get('anchor', '—')}")
    lines.append(f"**Статус:** {render_status(thread.get('status', 'open'))}")
    lines.append(f"**Создано:** {format_timestamp(thread.get('created', ''))}")
    lines.append(f"**Источники:** {', '.join(thread.get('source_ids', []))}")
    lines.append("")

    # Таблица entries
    lines.append("| # | Автор | Дата | Текст |")
    lines.append("|---|-------|------|-------|")

    for i, entry in enumerate(thread.get('entries', []), 1):
        author = entry.get('author', '—')
        date = format_timestamp(entry.get('timestamp', ''))
        text = entry.get('text', '').replace('|', '\\|').replace('\n', ' ')
        parent = f" (ответ на {entry.get('parent_id', '')})" if entry.get('parent_id') else ""
        lines.append(f"| {i} | {author} | {date} | {text}{parent} |")

    lines.append("")
    lines.append("---")
    lines.append("")
    return '\n'.join(lines)


def render_register(
    yaml_path: str,
    output_path: str,
) -> int:
    """
    Генерирует comments_register.md из threads.yaml.

    Returns:
        Количество threads в журнале.
    """
    data = load_threads(yaml_path)
    threads = data.get('threads', [])

    lines = []
    lines.append("<!-- AUTO-GENERATED from comments/threads.yaml — do not edit -->")
    lines.append("")
    lines.append("# Журнал комментариев")
    lines.append("")
    lines.append(f"Всего цепочек: {len(threads)}")
    lines.append(f"Всего комментариев: {sum(len(t.get('entries', [])) for t in threads)}")
    lines.append("")

    # Сводка по статусам
    status_counts = {}
    for t in threads:
        s = t.get('status', 'open')
        status_counts[s] = status_counts.get(s, 0) + 1

    if status_counts:
        lines.append("## Статусы")
        lines.append("")
        for status, count in sorted(status_counts.items()):
            lines.append(f"- {render_status(status)}: {count}")
        lines.append("")

    # Сводка по авторам
    author_counts = {}
    for t in threads:
        for entry in t.get('entries', []):
            author = entry.get('author', 'Unknown')
            author_counts[author] = author_counts.get(author, 0) + 1

    if author_counts:
        lines.append("## Авторы")
        lines.append("")
        for author, count in sorted(author_counts.items(), key=lambda x: -x[1]):
            lines.append(f"- **{author}**: {count} комментарий(ев)")
        lines.append("")

    # Threads
    lines.append("## Цепочки обсуждений")
    lines.append("")

    for i, thread in enumerate(threads, 1):
        lines.append(render_thread(thread, i))

    output = Path(output_path)
    output.write_text('\n'.join(lines), encoding='utf-8')
    print(f"[OK] Журнал создан: {output_path}")
    print(f"  Цепочек: {len(threads)}")
    print(f"  Комментариев: {sum(len(t.get('entries', [])) for t in threads)}")

    return len(threads)


def main():
    parser = argparse.ArgumentParser(
        description='Генерация comments_register.md из threads.yaml'
    )
    parser.add_argument(
        '--yaml', '-y', '--threads',
        default='comments/threads.yaml',
        help='Путь к threads.yaml (по умолчанию: comments/threads.yaml)',
    )
    parser.add_argument(
        '--output', '-o',
        default='comments_register.md',
        help='Выходной Markdown (по умолчанию: comments_register.md)',
    )

    args = parser.parse_args()

    render_register(
        yaml_path=args.yaml,
        output_path=args.output,
    )


if __name__ == '__main__':
    main()
