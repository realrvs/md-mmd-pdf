#!/usr/bin/env python3
"""
Мигратор существующих HTML-комментариев в формат [!COMMENT].

Конвертирует строки вида:
    <!-- Роман Соколов: комментарий 1 -->
в формат:
    > [!COMMENT] Роман Соколов, YYYY-MM-DD
    > комментарий 1
    >
    > Статус: открыт

Использование:
    python scripts/migrate_comments.py <input.md> [--dry-run] [--date YYYY-MM-DD]
"""

import argparse
import re
import sys
from datetime import date
from pathlib import Path


# Regex для парсинга существующих комментариев
# Формат: <!-- Автор: текст -->
COMMENT_PATTERN = re.compile(
    r'^<!--\s*'           # opening <!--
    r'(?P<author>[^:]+)'  # автор (до двоеточия)
    r':\s*'               # разделитель
    r'(?P<text>[^>]+)'    # текст комментария
    r'\s*-->$'            # closing -->
)


def parse_comment_line(line: str) -> dict | None:
    """
    Парсит строку HTML-комментария в структуру.
    Возвращает dict с author, text или None.
    """
    match = COMMENT_PATTERN.match(line.strip())
    if not match:
        return None

    author = match.group('author').strip()
    text = match.group('text').strip()

    return {
        'author': author,
        'text': text,
    }


def build_comment_block(comment: dict, comment_date: str) -> str:
    """
    Формирует блок [!COMMENT] из распаршенного комментария.
    """
    lines = [
        f"> [!COMMENT] {comment['author']}, {comment_date}",
        f"> {comment['text']}",
        f">",
        f"> Статус: открыт",
    ]
    return '\n'.join(lines)


def migrate_file(
    input_path: str,
    output_path: str | None = None,
    dry_run: bool = False,
    comment_date: str | None = None,
) -> tuple[int, int]:
    """
    Мигрирует все HTML-комментарии в файле в формат [!COMMENT].

    Returns:
        (converted_count, skipped_count)
    """
    if comment_date is None:
        comment_date = date.today().isoformat()

    src = Path(input_path)
    if not src.exists():
        print(f"Error: file not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    content = src.read_text(encoding='utf-8')
    lines = content.splitlines(keepends=True)

    converted = 0
    skipped = 0
    result_lines: list[str] = []
    i = 0

    while i < len(lines):
        line = lines[i]

        # Проверяем, является ли строка HTML-комментарием
        parsed = parse_comment_line(line)

        if parsed:
            # Добавляем пустую строку перед комментарием (если её нет)
            if result_lines and result_lines[-1].strip():
                result_lines.append('\n')

            comment_block = build_comment_block(parsed, comment_date)
            result_lines.append(comment_block + '\n')

            # Добавляем пустую строку после комментария
            result_lines.append('\n')

            converted += 1
        else:
            result_lines.append(line)

        i += 1

    output = ''.join(result_lines)

    if dry_run:
        print(f"[dry-run] {converted} комментариев будет конвертировано, {skipped} пропущено")
        print(f"[dry-run] Результат (первые 20 строк):")
        print('-' * 40)
        for line in output.splitlines()[:20]:
            print(line)
        print('-' * 40)
    else:
        out = Path(output_path or input_path)
        out.write_text(output, encoding='utf-8')
        print(f"Converted: {converted} comment(s)")
        print(f"Skipped:   {skipped} line(s)")
        print(f"Output:    {out}")

    return converted, skipped


def main():
    parser = argparse.ArgumentParser(
        description='Мигратор HTML-комментариев в формат [!COMMENT]'
    )
    parser.add_argument(
        'input',
        help='Путь к входному Markdown-файлу',
    )
    parser.add_argument(
        '-o', '--output',
        help='Путь к выходному файлу (по умолчанию — перезаписать входной)',
        default=None,
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Показать результат без записи',
    )
    parser.add_argument(
        '--date',
        help='Дата для комментариев (ISO: YYYY-MM-DD), по — сегодня',
        default=None,
    )

    args = parser.parse_args()

    migrate_file(
        input_path=args.input,
        output_path=args.output,
        dry_run=args.dry_run,
        comment_date=args.date,
    )


if __name__ == '__main__':
    main()
