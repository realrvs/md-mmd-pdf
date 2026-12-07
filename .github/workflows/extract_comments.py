#!/usr/bin/env python3
"""Extract and merge comments from PDF and DOCX files in PR."""

import argparse
import json
import os
import re
import pymupdf
from docx import Document


def decode_pdf_string(s):
    """Decode PDF string from UTF-16BE."""
    if s.startswith('<') and s.endswith('>'):
        hex_str = s[1:-1]
        if hex_str.upper().startswith('FEFF'):
            hex_str = hex_str[4:]
            return bytes.fromhex(hex_str).decode('utf-16-be')
        return bytes.fromhex(hex_str).decode('utf-8', errors='replace')
    return s


def extract_pdf_comments(pdf_path):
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
                for line in raw.strip().split('\n'):
                    line = line.strip()
                    if line.startswith('/'):
                        match = re.match(r'(/\S+)\s+(.+)', line)
                        if match:
                            fields[match.group(1)] = match.group(2).strip()
                
                content = decode_pdf_string(fields.get('/Contents', ''))
                author = decode_pdf_string(fields.get('/T', ''))
                
                comments.append({
                    "page": page_num + 1,
                    "content": content,
                    "author": author if author else "Unknown",
                    "type": annot.type[1],
                    "rect": [annot.rect.x0, annot.rect.y0, annot.rect.x1, annot.rect.y1]
                })
    
    doc.close()
    return comments


def extract_docx_comments(docx_path):
    """Extract comments from DOCX."""
    doc = Document(docx_path)
    comments = []
    
    if hasattr(doc, 'comments') and doc.comments:
        for comment in doc.comments:
            comments.append({
                "text": comment.text,
                "author": comment.author if comment.author else "Unknown",
                "initials": comment.initials,
                "paragraphs": [p.text for p in comment.paragraphs]
            })
    
    return comments


def main():
    parser = argparse.ArgumentParser(description='Extract and merge comments')
    parser.add_argument('--pdf-files', type=str, help='JSON array of PDF files')
    parser.add_argument('--docx-files', type=str, help='JSON array of DOCX files')
    parser.add_argument('--output', type=str, default='pr-comments.json', help='Output file')
    args = parser.parse_args()
    
    pdf_files = json.loads(args.pdf_files) if args.pdf_files else []
    docx_files = json.loads(args.docx_files) if args.docx_files else []
    
    all_comments = []
    
    # Extract from PDF
    for pdf_file in pdf_files:
        if os.path.exists(pdf_file):
            print(f"PDF: {pdf_file}")
            comments = extract_pdf_comments(pdf_file)
            for c in comments:
                c["source"] = pdf_file
                c["format"] = "pdf"
                all_comments.append(c)
            print(f"  Found: {len(comments)} annotations")
    
    # Extract from DOCX
    for docx_file in docx_files:
        if os.path.exists(docx_file):
            print(f"DOCX: {docx_file}")
            comments = extract_docx_comments(docx_file)
            for c in comments:
                c["source"] = docx_file
                c["format"] = "docx"
                all_comments.append(c)
            print(f"  Found: {len(comments)} comments")
    
    # Save results
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(all_comments, f, ensure_ascii=False, indent=2)
    
    print(f"\nTotal comments: {len(all_comments)}")
    print(f"Saved to: {args.output}")


if __name__ == '__main__':
    main()
