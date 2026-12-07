#!/usr/bin/env python3
"""Extract and merge comments from PDF and DOCX files in PR."""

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
    """Extract comments from DOCX with text binding."""
    doc = Document(docx_path)
    comments = []
    
    if hasattr(doc, 'comments') and doc.comments:
        for comment in doc.comments:
            # Find which paragraph/run the comment is bound to
            bound_text = ""
            for para in doc.paragraphs:
                for run in para.runs:
                    xml = run._element.xml
                    if f'commentReference' in xml:
                        match = re.search(r'w:id="(\d+)"', xml)
                        if match and int(match.group(1)) == comment.comment_id:
                            bound_text = para.text.strip()
                            break
                if bound_text:
                    break
            
            comments.append({
                "text": comment.text,
                "author": comment.author if comment.author else "Unknown",
                "initials": comment.initials,
                "bound_to": bound_text
            })
    
    return comments


def main():
    # Read file lists from environment variables
    pdf_files = json.loads(os.environ.get('PDF_FILES', '[]'))
    docx_files = json.loads(os.environ.get('DOCX_FILES', '[]'))
    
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
        else:
            print(f"PDF not found: {pdf_file}")
    
    # Extract from DOCX
    for docx_file in docx_files:
        if os.path.exists(docx_file):
            print(f"DOCX: {docx_file}")
            try:
                comments = extract_docx_comments(docx_file)
                for c in comments:
                    c["source"] = docx_file
                    c["format"] = "docx"
                    all_comments.append(c)
                print(f"  Found: {len(comments)} comments")
            except Exception as e:
                print(f"  Error reading {docx_file}: {e}")
        else:
            print(f"DOCX not found: {docx_file}")
    
    # Save results
    with open('pr-comments.json', 'w', encoding='utf-8') as f:
        json.dump(all_comments, f, ensure_ascii=False, indent=2)
    
    print(f"\nTotal comments: {len(all_comments)}")
    print(f"Saved to: pr-comments.json")


if __name__ == '__main__':
    main()
