#!/usr/bin/env bash
# Кроссплатформенный скрипт для генерации PDF из Markdown
# Работает на Linux, macOS, Windows (Git Bash, WSL)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MD_FILE="${SCRIPT_DIR}/text.md"
PDF_FILE="${SCRIPT_DIR}/text.pdf"
STYLE_FILE="${SCRIPT_DIR}/style.tex"

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

log_info()  { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn()  { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }
log_step()  { echo -e "${CYAN}[STEP]${NC} $1"; }

# Проверка аргументов
usage() {
    echo "Использование: $0 [OPTIONS]"
    echo ""
    echo "Опции:"
    echo "  -i, --input FILE    Входной Markdown файл (по умолчанию: text.md)"
    echo "  -o, --output FILE   Выходной PDF файл (по умолчанию: text.pdf)"
    echo "  -s, --style FILE    Файл стилей LaTeX (по умолчанию: style.tex)"
    echo "  -h, --help          Показать эту справку"
    exit 0
}

while [[ $# -gt 0 ]]; do
    case $1 in
        -i|--input)
            MD_FILE="$2"
            shift 2
            ;;
        -o|--output)
            PDF_FILE="$2"
            shift 2
            ;;
        -s|--style)
            STYLE_FILE="$2"
            shift 2
            ;;
        -h|--help)
            usage
            ;;
        *)
            log_error "Неизвестная опция: $1"
            exit 1
            ;;
    esac
done

# Проверка входных файлов
if [[ ! -f "$MD_FILE" ]]; then
    log_error "Файл '$MD_FILE' не найден!"
    exit 1
fi

# Проверка pandoc
if ! command -v pandoc &> /dev/null; then
    log_error "Pandoc не найден. Установите его:"
    log_error "  Linux: sudo apt install pandoc"
    log_error "  macOS: brew install pandoc"
    log_error "  Windows: choco install pandoc"
    exit 1
fi

# Проверка LaTeX
if ! command -v xelatex &> /dev/null; then
    log_error "XeLaTeX не найден. Установите TinyTeX или MiKTeX:"
    log_error "  TinyTeX: https://yihui.org/tinytex/"
    log_error "  MiKTeX: https://miktex.org/download"
    exit 1
fi

log_step "Генерация PDF из: $MD_FILE"

# Команда pandoc
pandoc "$MD_FILE" \
    -o "$PDF_FILE" \
    --pdf-engine=xelatex \
    --standalone \
    --toc \
    -N \
    -V "mainfont=Arial" \
    -V "fontsize=12pt" \
    -V "papersize=a4" \
    -V "geometry:top=25mm" \
    -V "geometry:bottom=25mm" \
    -V "geometry:left=20mm" \
    -V "geometry:right=20mm" \
    -V "colorlinks=true" \
    -V "linkcolor=blue" \
    -V "urlcolor=blue" \
    ${STYLE_FILE:+--include-in-header="$STYLE_FILE"}

if [[ $? -eq 0 ]]; then
    FILE_SIZE=$(stat -f%z "$PDF_FILE" 2>/dev/null || stat -c%s "$PDF_FILE" 2>/dev/null || echo "unknown")
    log_info "PDF успешно создан: $PDF_FILE"
    log_info "Размер файла: $FILE_SIZE байт"
else
    log_error "Ошибка при генерации PDF"
    exit 1
fi
