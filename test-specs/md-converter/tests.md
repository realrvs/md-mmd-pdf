# Test Suite: md-converter

## Functional Tests

### TC-001: PDF Generation Success
- **Type:** Functional
- **Covers:** FR-001
- **Priority:** P0
#### Steps
1. Given существует файл `test_input.md` с заголовком и текстом
2. When запускается `md-mmd-pdf pdf -i test_input.md -o test_output.pdf`
3. Then файл `test_output.pdf` создан
4. Then PDF содержит оглавление с заголовком
5. Then PDF использует Arial шрифт
6. Then PDF имеет поля 25mm/25mm/20mm/20mm

#### Data
- Input: `test_input.md` с "# Title\n\nSome text"
- Expected Output: `test_output.pdf` размером > 10KB

### TC-002: PDF Generation with Custom Style
- **Type:** Functional
- **Covers:** FR-001
- **Priority:** P1
#### Steps
1. Given существует `test_input.md` и `custom_style.tex`
2. When запускается `md-mmd-pdf pdf -i test_input.md -o test_output.pdf -s custom_style.tex`
3. Then файл `test_output.pdf` создан с применёнными стилями

#### Data
- Input: `custom_style.tex` с `\usepackage{fontspec}`
- Expected Output: PDF с кастомными стилями

### TC-003: PDF Generation Missing Pandoc
- **Type:** Functional
- **Covers:** FR-001
- **Priority:** P1
#### Steps
1. Given Pandoc не установлен в системе
2. When запускается `md-mmd-pdf pdf`
3. Then выводится сообщение "Pandoc не найден"
4. Then exit code = 1

#### Data
- Input: система без Pandoc
- Expected Output: понятная ошибка с инструкцией по установке

### TC-004: DOCX Generation Success
- **Type:** Functional
- **Covers:** FR-002
- **Priority:** P0
#### Steps
1. Given существует файл `test_input.md` с заголовками H1 и H2
2. When запускается `md-mmd-pdf docx -i test_input.md -o test_output.docx`
3. Then файл `test_output.docx` создан
4. Then DOCX содержит заголовок H1 "Title"
5. Then DOCX содержит заголовок H2 "Subtitle"

#### Data
- Input: `test_input.md` с "# Title\n\n## Subtitle\n\nText"
- Expected Output: `test_output.docx` с иерархией заголовков

### TC-005: PDF Annotation Extraction
- **Type:** Functional
- **Covers:** FR-003
- **Priority:** P0
#### Steps
1. Given существует `test_comments.pdf` с аннотацией (автор: "Test Author", текст: "Test Comment")
2. When запускается `md-mmd-pdf extract test_comments.pdf -o output.json`
3. Then `output.json` содержит 1 комментарий
4. Then комментарий имеет `author: "Test Author"`
5. Then комментарий имеет `content: "Test Comment"`
6. Then комментарий имеет `format: "pdf"`

#### Data
- Input: PDF с аннотацией UTF-16BE
- Expected Output: JSON с decoded автором и текстом

### TC-006: PDF Without Annotations
- **Type:** Functional
- **Covers:** FR-003
- **Priority:** P1
#### Steps
1. Given существует пустой PDF без аннотаций
2. When запускается `md-mmd-pdf extract empty.pdf -o output.json`
3. Then `output.json` содержит пустой массив `[]`
4. Then выводится предупреждение "No annotations found"

#### Data
- Input: пустой PDF
- Expected Output: пустой JSON + warning

### TC-007: DOCX Comment Extraction
- **Type:** Functional
- **Covers:** FR-004
- **Priority:** P0
#### Steps
1. Given существует `test_comments.docx` с комментарием (автор: "Reviewer", текст: "Fix this")
2. When запускается `md-mmd-pdf extract test_comments.docx -o output.json`
3. Then `output.json` содержит 1 комментарий
4. Then комментарий имеет `author: "Reviewer"`
5. Then комментарий имеет `text: "Fix this"`
6. Then комментарий имеет `bound_to: "Some text paragraph"`

#### Data
- Input: DOCX с комментарием
- Expected Output: JSON с author, text, bound_to

### TC-008: DOCX Without Comments
- **Type:** Functional
- **Covers:** FR-004
- **Priority:** P1
#### Steps
1. Given существует DOCX без комментариев
2. When запускается `md-mmd-pdf extract empty.docx -o output.json`
3. Then `output.json` содержит пустой массив `[]`
4. Then выводится предупреждение

#### Data
- Input: пустой DOCX
- Expected Output: пустой JSON + warning

### TC-009: Anchor-Based Rebinding Success
- **Type:** Functional
- **Covers:** FR-005
- **Priority:** P0
#### Steps
1. Given существует `text.md` со строкой "Unique text line"
2. Given существует комментарий с anchor "Unique text line"
3. When запускается извлечение с `--md text.md`
4. Then комментарий получает `line_number: 3`
5. Then комментарий получает `rebound: true`

#### Data
- Input: Markdown со строкой, комментарий с matching anchor
- Expected Output: comment с line_number=3, rebound=true

### TC-010: Anchor Not Found
- **Type:** Functional
- **Covers:** FR-005
- **Priority:** P1
#### Steps
1. Given существует `text.md` без строки "Nonexistent"
2. Given существует комментарий с anchor "Nonexistent"
3. When запускается извлечение с `--md text.md`
4. Then комментарий получает `line_number: null`
5. Then комментарий получает `rebound: false`

#### Data
- Input: Markdown без matching anchor
- Expected Output: comment с line_number=null, rebound=false

### TC-011: Unified Comments Aggregation
- **Type:** Functional
- **Covers:** FR-006
- **Priority:** P0
#### Steps
1. Given существуют `file1.pdf` (2 комментария), `file2.pdf` (1 комментарий), `file3.docx` (3 комментария)
2. When запускается `md-mmd-pdf extract file1.pdf file2.pdf file3.docx -o unified.json`
3. Then `unified.json` содержит 6 комментариев
4. Then каждый комментарий имеет поле `source` с именем файла
5. Then каждый комментарий имеет поле `format` ("pdf" или "docx")

#### Data
- Input: 3 файла с разным количеством комментариев
- Expected Output: unified.json с 6 комментариями

### TC-012: Empty Files List
- **Type:** Functional
- **Covers:** FR-010
- **Priority:** P1
#### Steps
1. Given пользователь не указал файлы
2. When запускается `md-mmd-pdf extract`
3. Then создаётся пустой JSON `[]`
4. Then выводится "No files provided"

#### Data
- Input: пустой список файлов
- Expected Output: пустой JSON + warning

### TC-013: File Not Found
- **Type:** Functional
- **Covers:** FR-010
- **Priority:** P1
#### Steps
1. Given пользователь указал несуществующий файл
2. When запускается `md-mmd-pdf extract nonexistent.pdf`
3. Then выводится "Warning: File 'nonexistent.pdf' not found, skipping"
4. Then создаётся пустой JSON `[]`

#### Data
- Input: несуществующий файл
- Expected Output: warning + пустой JSON

### TC-014: CLI Default Config
- **Type:** Functional
- **Covers:** FR-007
- **Priority:** P1
#### Steps
1. Given существует `config.yaml` с `markdown_file: "custom.md"`
2. When запускается `md-mmd-pdf pdf` без аргументов
3. Then используется `custom.md` как входной файл

#### Data
- Input: config.yaml с кастомными настройками
- Expected Output: использование конфига по умолчанию

### TC-015: CLI Override Config
- **Type:** Functional
- **Covers:** FR-007
- **Priority:** P1
#### Steps
1. Given существует `config.yaml` с `markdown_file: "default.md"`
2. When запускается `md-mmd-pdf pdf -i override.md`
3. Then используется `override.md`, а не `default.md`

#### Data
- Input: config.yaml + CLI-аргумент
- Expected Output: CLI-аргумент переопределяет конфиг

### TC-016: Custom Config via -c
- **Type:** Functional
- **Covers:** FR-007
- **Priority:** P2
#### Steps
1. Given существует `my-config.yaml`
2. When запускается `md-mmd-pdf pdf -c my-config.yaml`
3. Then используется `my-config.yaml` вместо `config.yaml`

#### Data
- Input: кастомный конфиг
- Expected Output: использование указанного конфига

### TC-017: GitHub Actions Auto-Processing
- **Type:** Integration
- **Covers:** FR-009
- **Priority:** P0
#### Steps
1. Given создан PR с файлами `test1.pdf` и `test1.docx`
2. When GitHub Actions workflow запускается
3. Then workflow находит 2 файла
4. Then извлекает комментарии
5. Then создаёт комментарий в PR с таблицей результатов

#### Data
- Input: PR с PDF/DOCX файлами
- Expected Output: PR comment с таблицей комментариев

## Performance Tests

### TC-PERF-001: Comment Extraction Performance
- **Type:** Performance
- **Covers:** NFR-001
- **Priority:** P1
#### Steps
1. Given существует PDF с 50 аннотациями
2. When запускается `md-mmd-pdf extract large.pdf -o output.json`
3. Then выполнение занимает ≤ 3 секунды

#### Data
- Input: PDF с 50 аннотациями
- Expected Output: ≤ 3 секунды

### TC-PERF-002: Large Document Processing
- **Type:** Performance
- **Covers:** NFR-001
- **Priority:** P2
#### Steps
1. Given существует Markdown с 1000 строк
2. When запускается `md-mmd-pdf pdf -i large.md -o large.pdf`
3. Then выполнение занимает ≤ 10 секунд

#### Data
- Input: Markdown 1000 строк
- Expected Output: ≤ 10 секунд

## Security Tests

### TC-SEC-001: Malformed PDF Handling
- **Type:** Security
- **Covers:** NFR-SEC-001
- **TM Ref:** TM-01
- **Priority:** P0
#### Steps
1. Given существует malformed PDF (повреждённый заголовок)
2. When запускается `md-mmd-pdf extract malformed.pdf -o output.json`
3. Then программа не crash
4. Then выводится warning "Error reading malformed.pdf"
5. Then создаётся пустой JSON `[]`

#### Data
- Input: повреждённый PDF
- Expected Output: graceful error + пустой JSON

### TC-SEC-002: Malformed DOCX Handling
- **Type:** Security
- **Covers:** NFR-SEC-002
- **TM Ref:** TM-02
- **Priority:** P0
#### Steps
1. Given существует malformed DOCX (невалидный ZIP)
2. When запускается `md-mmd-pdf extract malformed.docx -o output.json`
3. Then программа не crash
4. Then выводится warning
5. Then создаётся пустой JSON `[]`

#### Data
- Input: повреждённый DOCX
- Expected Output: graceful error + пустой JSON

### TC-SEC-003: No Network Requests
- **Type:** Security
- **Covers:** NFR-SEC-003
- **TM Ref:** TM-03
- **Priority:** P0
#### Steps
1. Given запускается `md-mmd-pdf extract test.pdf`
2. When выполняется обработка
3. Then нет исходящих сетевых соединений
4. Then нет DNS-запросов
5. Then нет HTTP-запросов

#### Data
- Input: любой PDF/DOCX
- Expected Output: 0 network connections

### TC-SEC-004: UTF-16BE Decoding
- **Type:** Security
- **Covers:** NFR-SEC-002
- **Priority:** P1
#### Steps
1. Given существует PDF с автором "Роман Соколов" в UTF-16BE с BOM
2. When запускается `md-mmd-pdf extract utf16.pdf -o output.json`
3. Then автор декодируется в "Роман Соколов"
4. Then нет символов замены (�)

#### Data
- Input: PDF с UTF-16BE аннотацией
- Expected Output: корректная кириллица

## Integration Tests

### TC-INT-001: Full Pipeline
- **Type:** E2E
- **Covers:** FR-001, FR-002, FR-006
- **Priority:** P0
#### Steps
1. Given существует `source.md` с заголовком и текстом
2. When запускается `md-mmd-pdf pdf -i source.md -o output.pdf`
3. When запускается `md-mmd-pdf docx -i source.md -o output.docx`
4. When добавляется комментарий в PDF через external tool
5. When запускается `md-mmd-pdf extract output.pdf -o comments.json`
6. Then `output.pdf` создан
7. Then `output.docx` создан
8. Then `comments.json` содержит комментарий

#### Data
- Input: Markdown → PDF + DOCX → Comment
- Expected Output: все артефакты созданы

### TC-INT-002: Config + CLI Override
- **Type:** Integration
- **Covers:** FR-007, FR-008
- **Priority:** P1
#### Steps
1. Given существует `test-config.yaml` с `fonts.main: "Times New Roman"`
2. When запускается `md-mmd-pdf pdf -c test-config.yaml -i source.md -o output.pdf`
3. Then используется Times New Roman вместо Arial
4. Then PDF сгенерирован успешно

#### Data
- Input: кастомный конфиг + CLI-аргументы
- Expected Output: PDF с кастомным шрифтом
