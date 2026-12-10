#!/usr/bin/env python3
"""
Валидация структуры DOCX перед импортом комментариев.

Проверяет:
- Файл является валидным ZIP/DOCX
- Содержит word/comments.xml
- comments.xml имеет корректную XML-структуру

Использование:
    python scripts/validate_docx.py <file.docx>
"""

import argparse
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path


COMMENT_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
COMMENT_ATTR = '{' + COMMENT_NS + '}'


def validate_docx(docx_path: str) -> tuple[bool, list[str]]:
    """
    Валидирует DOCX файл.

    Returns:
        (is_valid, list_of_errors)
    """
    errors = []
    path = Path(docx_path)

    # 1. Проверка существования
    if not path.exists():
        return False, [f"File not found: {docx_path}"]

    # 2. Проверка ZIP
    try:
        with zipfile.ZipFile(path, 'r') as zf:
            namelist = zf.namelist()
            comments_xml = 'word/comments.xml'

            # 3. Проверка presence comments.xml
            if comments_xml not in namelist:
                return False, [f"Missing {comments_xml} in DOCX"]

            # 4. Проверка XML-структуры
            try:
                xml_content = zf.read(comments_xml)
                tree = ET.fromstring(xml_content)
            except ET.ParseError as e:
                return False, [f"Invalid XML in {comments_xml}: {e}"]

            # 5. Проверка наличия комментариев
            comments = tree.findall(f'{COMMENT_ATTR}comment')
            if not comments:
                errors.append(
                    f"Warning: {comments_xml} exists but contains 0 comments"
                )

    except zipfile.BadZipFile:
        return False, ["Invalid ZIP/DOCX file"]

    return len(errors) == 0, errors


def main():
    parser = argparse.ArgumentParser(
        description='Валидация структуры DOCX для импорта комментариев'
    )
    parser.add_argument(
        'docx',
        help='Путь к DOCX файлу',
    )

    args = parser.parse_args()

    is_valid, errors = validate_docx(args.docx)

    if is_valid:
        print(f"OK: {args.docx} is valid")
        sys.exit(0)
    else:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
