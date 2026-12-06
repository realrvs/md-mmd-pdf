# md-mmd-pdf

Конвертация Markdown в PDF с поддержкой комментариев.

## Возможности

- Генерация PDF из Markdown с помощью Pandoc и XeLaTeX
- Минималистичное оформление с Arial, заголовками и шапкой
- Извлечение комментариев из PDF-аннотаций (автор, текст, позиция)
- Привязка комментариев к строкам документа
- Объединение комментариев из нескольких файлов

## Структура

```
├── text.md                  # Исходный Markdown
├── text.pdf                 # Сгенерированный PDF
├── text_with_comments.md    # Markdown с комментариями
├── images/                  # Изображения
├── comments/                # PDF-файлы с комментариями
│   ├── text1.pdf
│   ├── text2.pdf
│   └── unified.json         # Объединённые комментарии
├── generate-pdf.ps1         # Скрипт генерации PDF
├── process_comments.py      # Обработка комментариев
├── style.tex                # Стили оформления
└── minimal.tex              # Шаблоны
```

## Быстрый старт

### Генерация PDF

```powershell
powershell -ExecutionPolicy Bypass -File generate-pdf.ps1
```

### Обработка комментариев

```powershell
python process_comments.py
```

## Требования

- Pandoc 3.x
- TinyTeX / MiKTeX (XeLaTeX)
- Python 3.12+ с PyMuPDF
