#!/usr/bin/env python3
"""
Полный цикл: apply -> export -> merge -> apply -> render.
Проверяет идемпотентность, мёрж по source_id, цепочки, orphaned.

Использование:
    python tests/test_full_cycle.py \\
        --docx clean.docx \\
        --threads threads.yaml
"""

import argparse
import shutil
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml


COMMENT_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": COMMENT_NS}
W_ID = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}id"
W_AUTHOR = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}author"

TMP = Path("tests/_tmp")
TMP.mkdir(parents=True, exist_ok=True)


def run(cmd: list, check: bool = True) -> subprocess.CompletedProcess:
    """Запускает команду и возвращает результат."""
    print(f"\n$ {' '.join(str(c) for c in cmd)}")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.stdout:
        print(r.stdout)
    if r.stderr:
        print(r.stderr, file=sys.stderr)
    if check and r.returncode != 0:
        raise RuntimeError(f"Команда упала: {cmd}")
    return r


def read_threads(path: Path) -> dict:
    """Загружает threads.yaml."""
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def count_live_comments(docx_path: Path) -> int:
    """Считает количество комментариев в DOCX."""
    with zipfile.ZipFile(docx_path) as zf:
        if "word/comments.xml" not in zf.namelist():
            return 0
        tree = ET.fromstring(zf.read("word/comments.xml"))
    return len(tree.findall("w:comment", NS))


def list_live_comment_ids(docx_path: Path) -> list:
    """Возвращает список w:id комментариев в DOCX."""
    with zipfile.ZipFile(docx_path) as zf:
        if "word/comments.xml" not in zf.namelist():
            return []
        tree = ET.fromstring(zf.read("word/comments.xml"))
    return [c.get(W_ID) for c in tree.findall("w:comment", NS)]


def add_comment_via_word_emulation(
    docx_path: Path,
    anchor_text: str,
    author: str,
    text: str,
) -> str:
    """
    Эмулирует добавление комментария в Word: добавляет w:comment
    в comments.xml и commentReference в document.xml к параграфу с anchor_text.
    Возвращает w:id нового комментария.
    """
    tmp_dir = TMP / "add_comment"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    tmp_dir.mkdir(parents=True)

    with zipfile.ZipFile(docx_path) as zf:
        zf.extractall(tmp_dir)

    comments_xml = tmp_dir / "word" / "comments.xml"
    doc_xml = tmp_dir / "word" / "document.xml"

    # 1. Определяем следующий w:id
    tree = ET.parse(comments_xml)
    root = tree.getroot()
    existing = [int(c.get(W_ID)) for c in root.findall("w:comment", NS)]
    new_id = str(max(existing) + 1 if existing else 0)

    # 2. Добавляем w:comment
    comment = ET.SubElement(root, f"{{{COMMENT_NS}}}comment")
    comment.set(W_ID, new_id)
    comment.set(W_AUTHOR, author)
    comment.set(
        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}date",
        "2024-06-10T10:00:00Z",
    )
    p = ET.SubElement(comment, f"{{{COMMENT_NS}}}p")
    r = ET.SubElement(p, f"{{{COMMENT_NS}}}r")
    t = ET.SubElement(r, f"{{{COMMENT_NS}}}t")
    t.text = text
    tree.write(comments_xml, xml_declaration=True, encoding="UTF-8")

    # 3. Добавляем commentRangeStart, commentReference, commentRangeEnd
    dtree = ET.parse(doc_xml)
    droot = dtree.getroot()
    body = droot.find("w:body", NS)
    target = None
    for para in body.findall("w:p", NS):
        text_el = para.find(".//w:t", NS)
        if text_el is not None and anchor_text in (text_el.text or ""):
            target = para
            break
    if target is None:
        raise RuntimeError(f"anchor не найден в document.xml: {anchor_text}")

    start = ET.SubElement(target, f"{{{COMMENT_NS}}}commentRangeStart")
    start.set(W_ID, new_id)
    ref_run = ET.SubElement(target, f"{{{COMMENT_NS}}}r")
    ref = ET.SubElement(ref_run, f"{{{COMMENT_NS}}}commentReference")
    ref.set(W_ID, new_id)
    end = ET.SubElement(target, f"{{{COMMENT_NS}}}commentRangeEnd")
    end.set(W_ID, new_id)
    dtree.write(doc_xml, xml_declaration=True, encoding="UTF-8")

    # 4. Запаковываем обратно
    if docx_path.exists():
        docx_path.unlink()
    with zipfile.ZipFile(docx_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in tmp_dir.rglob("*"):
            if f.is_file():
                zf.write(f, f.relative_to(tmp_dir))

    return new_id


def remove_comment_from_docx(docx_path: Path, comment_id: str) -> None:
    """Удаляет комментарий из comments.xml DOCX."""
    tmp_dir = TMP / "del_comment"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    tmp_dir.mkdir(parents=True)

    with zipfile.ZipFile(docx_path) as zf:
        zf.extractall(tmp_dir)

    comments_xml = tmp_dir / "word" / "comments.xml"
    tree = ET.parse(comments_xml)
    root = tree.getroot()
    for c in list(root.findall("w:comment", NS)):
        if c.get(W_ID) == comment_id:
            root.remove(c)
    tree.write(comments_xml, xml_declaration=True, encoding="UTF-8")

    if docx_path.exists():
        docx_path.unlink()
    with zipfile.ZipFile(docx_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in tmp_dir.rglob("*"):
            if f.is_file():
                zf.write(f, f.relative_to(tmp_dir))


def main():
    ap = argparse.ArgumentParser(
        description="Полный цикл: apply -> export -> merge -> apply -> render"
    )
    ap.add_argument("--docx", default="clean.docx", help="Чистый DOCX")
    ap.add_argument("--threads", default="threads.yaml", help="threads.yaml")
    ap.add_argument("--work", default=str(TMP), help="Рабочая директория")
    args = ap.parse_args()

    docx_path = Path(args.docx)
    threads_path = Path(args.threads)
    work = Path(args.work)
    work.mkdir(parents=True, exist_ok=True)

    # Создаём минимальный threads.yaml для теста
    test_threads = work / "test_threads.yaml"
    test_threads.write_text(
        yaml.dump(
            {
                "threads": [
                    {
                        "id": "TH-001",
                        "anchor": "1. Введение",
                        "anchor_hash": "sha256:test1",
                        "status": "open",
                        "created": "2024-06-10T10:00:00Z",
                        "source_ids": ["0"],
                        "entries": [
                            {
                                "id": "C-101",
                                "source_id": "0",
                                "author": "Иванов И.И.",
                                "timestamp": "2024-06-10T10:00:00Z",
                                "text": "Предлагаю добавить метрику.",
                                "parent_id": None,
                            }
                        ],
                    },
                    {
                        "id": "TH-002",
                        "anchor": "2. Технические требования",
                        "anchor_hash": "sha256:test2",
                        "status": "open",
                        "created": "2024-06-10T10:00:00Z",
                        "source_ids": ["1"],
                        "entries": [
                            {
                                "id": "C-201",
                                "source_id": "1",
                                "author": "Петрова А.С.",
                                "timestamp": "2024-06-10T10:00:00Z",
                                "text": "Согласен.",
                                "parent_id": None,
                            }
                        ],
                    },
                    {
                        "id": "TH-003",
                        "anchor": "3. Функциональные требования",
                        "anchor_hash": "sha256:test3",
                        "status": "open",
                        "created": "2024-06-10T10:00:00Z",
                        "source_ids": ["2"],
                        "entries": [
                            {
                                "id": "C-301",
                                "source_id": "2",
                                "author": "Иванов И.И.",
                                "timestamp": "2024-06-10T10:00:00Z",
                                "text": "Нужно уточнить.",
                                "parent_id": None,
                            }
                        ],
                    },
                ]
            },
            allow_unicode=True,
            default_flow_style=False,
        ),
        encoding="utf-8",
    )

    applied1 = work / "applied1.docx"
    applied2 = work / "applied2.docx"
    register = work / "comments_register.md"

    # ===================================================================
    # ШАГ 1: apply_comments.py (clean -> applied1)
    # ===================================================================
    print("=" * 60)
    print("ШАГ 1: apply_comments.py (clean -> applied1)")
    print("=" * 60)
    run(
        [
            sys.executable,
            "scripts/apply_comments.py",
            "--docx", str(docx_path),
            "--yaml", str(test_threads),
            "--output", str(applied1),
        ]
    )
    n1 = count_live_comments(applied1)
    print(f"[CHECK] Живых комментариев в applied1: {n1}")
    assert n1 == 3, f"Ожидалось 3, получено {n1}"

    # ===================================================================
    # ШАГ 2-3: эмулируем добавление нового комментария в Word
    # ===================================================================
    print("=" * 60)
    print("ШАГ 2-3: эмулируем добавление нового комментария в Word")
    print("=" * 60)
    new_id = add_comment_via_word_emulation(
        applied1,
        anchor_text="2. Технические требования",
        author="Сидоров К.В.",
        text="Тест: новый комментарий",
    )
    print(f"[INFO] Новый w:id = {new_id}")
    n2 = count_live_comments(applied1)
    assert n2 == 4, f"Ожидалось 4, получено {n2}"
    ids2 = list_live_comment_ids(applied1)
    print(f"[CHECK] w:id в applied1: {ids2}")

    # ===================================================================
    # ШАГ 4: export_comments_to_md.py --merge (applied1 -> threads.yaml)
    # ===================================================================
    print("=" * 60)
    print("ШАГ 4: export_comments_to_md.py --merge (applied1 -> threads.yaml)")
    print("=" * 60)
    run(
        [
            sys.executable,
            "scripts/export_comments_to_md.py",
            "--docx", str(applied1),
            "--yaml", str(test_threads),
            "--merge",
        ]
    )
    data = read_threads(test_threads)
    all_source_ids = []
    for th in data["threads"]:
        all_source_ids.extend(th.get("source_ids", []))
        for e in th["entries"]:
            assert "source_id" in e, f"Нет source_id у entry {e['id']}"
    print(f"[CHECK] source_ids в threads.yaml: {all_source_ids}")
    assert new_id in all_source_ids, f"Новый w:id {new_id} не попал в YAML"

    th2 = next(t for t in data["threads"] if t["id"] == "TH-002")
    assert len(th2["entries"]) == 2, (
        f"В TH-002 ожидалось 2 entry, получено {len(th2['entries'])}"
    )
    print("[CHECK] TH-002 содержит 2 entry (цепочка) — OK")

    # ===================================================================
    # ШАГ 5: повторный export — идемпотентность
    # ===================================================================
    print("=" * 60)
    print("ШАГ 5: повторный export --merge — идемпотентность")
    print("=" * 60)
    # Сравниваем YAML без учёта timestamp (они меняются при каждой записи)
    data_before = read_threads(test_threads)
    # Нормализуем: сбрасываем timestamps для сравнения
    for th in data_before["threads"]:
        for e in th["entries"]:
            e["timestamp"] = "NORM"
    before_normalized = yaml.dump(data_before, allow_unicode=True, default_flow_style=False)

    run(
        [
            sys.executable,
            "scripts/export_comments_to_md.py",
            "--docx", str(applied1),
            "--yaml", str(test_threads),
            "--merge",
        ]
    )
    data_after = read_threads(test_threads)
    for th in data_after["threads"]:
        for e in th["entries"]:
            e["timestamp"] = "NORM"
    after_normalized = yaml.dump(data_after, allow_unicode=True, default_flow_style=False)
    assert before_normalized == after_normalized, (
        "Повторный export изменил threads.yaml (не идемпотентен)"
    )
    print("[CHECK] threads.yaml не изменился (без учёта timestamp) — OK")

    # ===================================================================
    # ШАГ 6: apply_comments.py повторно (clean -> applied2)
    # ===================================================================
    print("=" * 60)
    print("ШАГ 6: apply_comments.py (clean -> applied2)")
    print("=" * 60)
    run(
        [
            sys.executable,
            "scripts/apply_comments.py",
            "--docx", str(docx_path),
            "--yaml", str(test_threads),
            "--output", str(applied2),
        ]
    )
    n3 = count_live_comments(applied2)
    print(f"[CHECK] Живых комментариев в applied2: {n3}")
    assert n3 == 4, f"Ожидалось 4, получено {n3}"

    # ===================================================================
    # ШАГ 7: render_register.py (threads.yaml -> comments_register.md)
    # ===================================================================
    print("=" * 60)
    print("ШАГ 7: render_register.py (threads.yaml -> comments_register.md)")
    print("=" * 60)
    run(
        [
            sys.executable,
            "scripts/render_register.py",
            "--yaml", str(test_threads),
            "--output", str(register),
        ]
    )
    md = register.read_text(encoding="utf-8")
    assert "AUTO-GENERATED" in md, "Нет шапки AUTO-GENERATED"
    assert "Тест: новый комментарий" in md, "Новый комментарий не попал в журнал"
    assert "Иванов И.И." in md and "Петрова А.С." in md and "Сидоров К.В." in md
    print("[CHECK] Журнал содержит все авторы и новый комментарий — OK")

    # ===================================================================
    # ШАГ 8-9: удаление комментария в Word (эмуляция)
    # ===================================================================
    print("=" * 60)
    print("ШАГ 8-9: удаление комментария в Word (эмуляция)")
    print("=" * 60)
    remove_comment_from_docx(applied1, "0")

    run(
        [
            sys.executable,
            "scripts/export_comments_to_md.py",
            "--docx", str(applied1),
            "--yaml", str(test_threads),
            "--merge",
        ]
    )
    data = read_threads(test_threads)
    th1 = next(t for t in data["threads"] if t["id"] == "TH-001")
    assert th1.get("status") == "orphaned", (
        f"TH-001 должен быть orphaned, получено {th1.get('status')}"
    )
    assert th1["entries"], "Entry в orphaned thread не должны удаляться"
    print("[CHECK] TH-001 помечен orphaned, entry сохранены — OK")

    # ===================================================================
    # Итог
    # ===================================================================
    print("\n" + "=" * 60)
    print("ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ")
    print("=" * 60)


if __name__ == "__main__":
    main()
