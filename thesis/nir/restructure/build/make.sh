#!/bin/bash
# Сборка отчёта НИР: DOCX и PDF в out/. Два прохода для номеров страниц в содержании.
set -euo pipefail
cd "$(dirname "$0")"
export PATH=$HOME/.local/bin:/opt/homebrew/bin:/Applications/LibreOffice.app/Contents/MacOS:$PATH
run() { uv run -q --no-project --python 3.13 --with python-docx==1.1.2 --with docxcompose==1.4.0 --with "setuptools<81" --with pillow python build.py "$@" 2>/dev/null; }
pdf() { soffice --headless --convert-to pdf --outdir out out/report.docx >/dev/null 2>&1; }
run; pdf
python3 pages.py out/report.pdf out/headings.json > out/pages.json
for i in 1 2; do
  run out/pages.json; pdf
  python3 pages.py out/report.pdf out/headings.json > out/pages2.json
  if cmp -s out/pages.json out/pages2.json; then break; fi
  mv out/pages2.json out/pages.json
done
pdfinfo out/report.pdf | grep Pages
