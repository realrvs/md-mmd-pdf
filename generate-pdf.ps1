# Script for generating PDF from Markdown via Pandoc

$ErrorActionPreference = "Stop"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

$markdownFile = Join-Path $scriptDir "text.md"
$pdfFile = Join-Path $scriptDir "text.pdf"
$styleFile = Join-Path $scriptDir "style.tex"

if (-not (Test-Path $markdownFile)) {
    Write-Error "File '$markdownFile' not found!"
    exit 1
}

Write-Host "Generating PDF from: $markdownFile" -ForegroundColor Green

$pandocArgs = @(
    $markdownFile,
    "-o", $pdfFile,
    "--pdf-engine=xelatex",
    "--include-in-header=$styleFile",
    "-V", "fontsize=12pt",
    "-V", "papersize=a4",
    "-V", "geometry:top=25mm",
    "-V", "geometry:bottom=25mm",
    "-V", "geometry:left=20mm",
    "-V", "geometry:right=20mm",
    "-V", "mainfont=Arial",
    "-V", "sansfont=Arial",
    "-V", "monofont=Consolas",
    "-V", "colorlinks=true",
    "-V", "linkcolor=blue",
    "-V", "urlcolor=blue",
    "-V", "toc-depth=2",
    "-V", "numbersections=false",
    "--standalone",
    "--toc",
    "-N",
    "--metadata", "title=Document"
)

Write-Host "Running: pandoc $($pandocArgs -join ' ')" -ForegroundColor Yellow

try {
    $process = Start-Process -FilePath "pandoc" -ArgumentList $pandocArgs -NoNewWindow -Wait -PassThru
    if ($process.ExitCode -eq 0) {
        Write-Host "PDF successfully created: $pdfFile" -ForegroundColor Green
        $pdfInfo = Get-Item $pdfFile
        Write-Host "File size: $($pdfInfo.Length) bytes" -ForegroundColor Cyan
    } else {
        Write-Error "Error generating PDF. Exit code: $($process.ExitCode)"
        exit 1
    }
} catch {
    Write-Error "Error: $_"
    Write-Host ""
    Write-Host "LaTeX (MiKTeX or TeX Live) is required for PDF generation." -ForegroundColor Red
    Write-Host "Download: https://miktex.org/download" -ForegroundColor Yellow
    exit 1
}
