"""Extract comments from PDF and DOCX files."""

import json
import re
import pymupdf
from docx import Document
from pathlib import Path


def decode_pdf_string(s: str) -> str:
    """Decode PDF string from UTF-16BE."""
    if s.startswith("<") and s.endswith(">"):
        hex_str = s[1:-1]
        if hex_str.upper().startswith("FEFF"):
            hex_str = hex_str[4:]
            return bytes.fromhex(hex_str).decode("utf-16-be")
        return bytes.fromhex(hex_str).decode("utf-8", errors="replace")
    return s


def extract_pdf_comments(pdf_path: str) -> list:
    """Extract annotations from PDF."""
    doc = pymupdf.open(pdf_path)
    comments = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        annots = page.annots()

        if annots:
            for annot in annots:
                xref = annot.xref
                raw = doc.xref_object(xref)

                fields = {}
                for line in raw.strip().split("\n"):
                    line = line.strip()
                    if line.startswith("/"):
                        match = re.match(r"(/\S+)\s+(.+)", line)
                        if match:
                            fields[match.group(1)] = match.group(2).strip()

                content = decode_pdf_string(fields.get("/Contents", ""))
                author = decode_pdf_string(fields.get("/T", ""))

                comments.append({
                    "page": page_num + 1,
                    "content": content,
                    "author": author if author else "Unknown",
                    "type": annot.type[1],
                })

    doc.close()
    return comments


def extract_docx_comments(docx_path: str) -> list:
    """Extract comments from DOCX."""
    doc = Document(docx_path)
    comments = []

    if hasattr(doc, "comments") and doc.comments:
        for comment in doc.comments:
            bound_text = ""
            for para in doc.paragraphs:
                for run in para.runs:
                    xml = run._element.xml
                    if "commentReference" in xml:
                        match = re.search(r'w:id="(\d+)"', xml)
                        if match and int(match.group(1)) == comment.comment_id:
                            bound_text = para.text.strip()
                            break
                if bound_text:
                    break

            comments.append({
                "text": comment.text,
                "author": comment.author if comment.author else "Unknown",
                "bound_to": bound_text,
            })

    return comments


def run(files: list, output: str) -> None:
    """Extract comments from files."""
    all_comments = []

    for file_path in files:
        path = Path(file_path)

        if not path.exists():
            print(f"Warning: File '{file_path}' not found, skipping")
            continue

        if path.suffix == ".pdf":
            print(f"PDF: {file_path}")
            comments = extract_pdf_comments(str(path))
            for c in comments:
                c["source"] = file_path
                c["format"] = "pdf"
                all_comments.append(c)
            print(f"  Found: {len(comments)} annotations")

        elif path.suffix == ".docx":
            print(f"DOCX: {file_path}")
            comments = extract_docx_comments(str(path))
            for c in comments:
                c["source"] = file_path
                c["format"] = "docx"
                all_comments.append(c)
            print(f"  Found: {len(comments)} comments")

    with open(output, "w", encoding="utf-8") as f:
        json.dump(all_comments, f, ensure_ascii=False, indent=2)

    print(f"\nTotal: {len(all_comments)} comments")
    print(f"Saved to: {output}")
