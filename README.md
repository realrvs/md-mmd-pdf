# md-mmd-pdf

Конвертация Markdown в PDF и DOCX с автоматическим извлечением комментариев и ответов из аннотаций.

## Возможности

- **Генерация PDF** из Markdown через Pandoc и XeLaTeX
- **Минималистичное оформление** — Arial, заголовки, шапка, оглавление
- **Генерация DOCX** из Markdown с сохранением структуры
- **Извлечение комментариев** из PDF-аннотаций и DOCX-комментариев
- **Извлечение авторов** из обоих форматов
- **Привязка комментариев** к строкам документа
- **Генерация таблиц** с комментариями и ответами в формате Markdown

## Структура

```
├── text.md                  # Исходный Markdown
├── text.pdf                 # Сгенерированный PDF
├── text_with_comments.md    # Markdown с комментариями
├── text_with_comments.docx  # DOCX с комментариями
├── images/                  # Изображения
├── comments/                # Файлы с комментариями
│   ├── text1.pdf / text1.docx
│   ├── text2.pdf / text2.docx
│   ├── text3.docx           # LibreOffice комментарии
│   ├── unified.json         # Объединённые комментарии
│   └── text3_table.md       # Таблица комментарий/ответ
├── generate-pdf.ps1         # Генерация PDF
├── generate-docx.py         # Генерация DOCX
├── process_comments.py      # Извлечение комментариев
├── style.tex                # Стили оформления
└── README.md
```

## Быстрый старт

### Генерация PDF

```powershell
powershell -ExecutionPolicy Bypass -File generate-pdf.ps1
```

### Генерация DOCX

```powershell
python generate-docx.py
```

### Обработка комментариев

```powershell
python process_comments.py
```

### Обработка комментариев из LibreOffice

```powershell
python process_text3.py
```

## Требования

- Pandoc 3.x
- TinyTeX / MiKTeX (XeLaTeX)
- Python 3.12+ с библиотеками: `pymupdf`, `python-docx`

## Лицензия

MIT
