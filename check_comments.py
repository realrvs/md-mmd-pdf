from docx import Document
import os

def extract_docx_comments(docx_path):
    """Извлекает комментарии из DOCX файла"""
    doc = Document(docx_path)
    comments = []
    
    # Комментарии в DOCX хранятся в doc.comments
    if hasattr(doc, 'comments') and doc.comments:
        for comment in doc.comments:
            # Проверяем доступные атрибуты
            available = [attr for attr in dir(comment) if not attr.startswith('_')]
            print(f"  Доступные атрибуты: {available}")
            
            comment_data = {
                "text": comment.text,
                "author": comment.author,
                "initials": comment.initials,
            }
            comments.append(comment_data)
    
    return comments

# Пути
comments_dir = r"D:\downloads\AI\md-mmd-pdf\comments"

for filename in sorted(os.listdir(comments_dir)):
    if filename.endswith('.docx'):
        print(f"\n=== {filename} ===")
        comments = extract_docx_comments(os.path.join(comments_dir, filename))
        print(f"  Комментариев: {len(comments)}")
        for i, c in enumerate(comments):
            print(f"  [{i+1}] Автор: '{c['author']}', Текст: '{c['text']}'")
